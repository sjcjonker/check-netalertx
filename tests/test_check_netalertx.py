import importlib.machinery
import importlib.util
import pathlib
import unittest

path = pathlib.Path(__file__).resolve().parents[1] / "check_netalertx"
loader = importlib.machinery.SourceFileLoader("check_netalertx", str(path))
spec = importlib.util.spec_from_loader(loader.name, loader)
plugin = importlib.util.module_from_spec(spec)
loader.exec_module(plugin)


class Checks(unittest.TestCase):
    def metrics(self, new=0):
        return "\n".join("netalertx_{}_devices {}".format(k, new if k == "new" else 12)
                         for k in plugin.METRICS)

    def test_inventory(self):
        status, output = plugin.evaluate("inventory", self.metrics(), 0, 5)
        self.assertEqual(status, 0)
        self.assertIn("connected=12", output)

    def test_new(self):
        for count, expected in ((0, 0), (1, 1), (5, 1), (6, 2)):
            self.assertEqual(plugin.evaluate("new", self.metrics(count), 0, 5)[0], expected)

    def test_missing(self):
        with self.assertRaises(plugin.CheckError):
            plugin.parse_metrics("netalertx_new_devices 0")

    def test_error_comment(self):
        with self.assertRaises(plugin.CheckError):
            plugin.parse_metrics(self.metrics() + "\n# Error loading devices data")

    def test_duplicate(self):
        with self.assertRaises(plugin.CheckError):
            plugin.parse_metrics(self.metrics() + "\nnetalertx_new_devices 0")

    def test_health(self):
        self.assertEqual(plugin.evaluate("health",
            '{"success":true,"mem_usage_pct":85,"storage_pct":20,"db_size_mb":1}', 80, 90)[0], 1)

    def test_invalid_health(self):
        with self.assertRaises(plugin.CheckError):
            plugin.evaluate("health", '{"success":true}', 80, 90)

    def test_freshness(self):
        def row(name, stamp):
            return 'netalertx_plugin_last_success_timestamp_seconds{plugin="%s"} %d' % (name, stamp)
        for age, expected in ((900, 0), (1800, 0), (1801, 1), (2701, 2)):
            body = row("SNMPDSC", 10000-age) + "\n" + row("UNIFIAPI", 9900)
            status, output = plugin.evaluate_freshness(body, 1800, 2700, ["SNMPDSC", "UNIFIAPI"], now=10000)
            self.assertEqual(status, expected)
            self.assertIn("snmpdsc_age=", output)
        self.assertEqual(plugin.evaluate_freshness("", 1800, 2700, ["SNMPDSC"], now=10000)[0], 2)
        with self.assertRaises(plugin.CheckError):
            plugin.evaluate_freshness(row("SNMPDSC", 10001), 1800, 2700, ["SNMPDSC"], now=10000)
        with self.assertRaises(plugin.CheckError):
            plugin.evaluate_freshness(row("SNMPDSC", 9999) + "\n" + row("SNMPDSC", 9999),
                                      1800, 2700, ["SNMPDSC"], now=10000)

    def test_http_denied(self):
        from types import SimpleNamespace
        with self.assertRaises(plugin.CheckError):
            plugin.fetch(SimpleNamespace(host="http://example.org", allow_http=False), "token", "/metrics")


if __name__ == "__main__":
    unittest.main()
