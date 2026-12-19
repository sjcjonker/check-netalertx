# check-netalertx

Nagios monitoring plugin for NetAlertX, using its official authenticated REST API.
Python 3.9+; standard library only.

## Usage

```sh
./check_netalertx -H https://netalertx-api.example.org --token-file /etc/nagios4/netalertx.token -m inventory
./check_netalertx -H https://netalertx-api.example.org --token-file /etc/nagios4/netalertx.token -m health
./check_netalertx -H https://netalertx-api.example.org --token-file /etc/nagios4/netalertx.token -m new -w 0 -c 5
```

Set the NetAlertX API_TOKEN in the token file (readable only by the Nagios account).
Alternatively use the NETALERTX_API_TOKEN environment variable. This is the NetAlertX token, not the UniFi key.
The API token may grant broad privileges; protect it accordingly.

Use an HTTPS reverse proxy to the API backend (normally port 20212), not the web UI on 20211 or its internal /server route. Restrict access to the monitoring host and expose only GET /health and /metrics where possible. HTTP requires explicit --allow-http and sends the token in cleartext. TLS certificate validation is mandatory for HTTPS; use --ca-file for a private CA. Redirects are rejected. No secrets or response bodies are printed.

## Modes

- inventory: device counts as performance data; no count thresholds.
- health: authenticated /health response and basic resource metrics. Default warning/critical thresholds of 80/90 percent apply to memory and storage.
- new: number of devices marked new by NetAlertX; warning/critical thresholds are upper bounds (alert when exceeded). Defaults 0/5. This is not a count of previously unseen devices since the last check.

Exit codes: 0 OK, 1 WARNING, 2 CRITICAL, 3 UNKNOWN (configuration, authentication, transport or invalid response). API failures do not produce OK.
Timeout defaults to 10 seconds. On Linux a process alarm also bounds total runtime.

- freshness: age in seconds of the last successful local discovery per selected plugin, using `netalertx_plugin_last_success_timestamp_seconds`. Repeat `--plugin` to monitor multiple plugins. Defaults 1800/2700 seconds (warning/critical when exceeded). Missing timestamps are CRITICAL, invalid/future timestamps and duplicate metrics are UNKNOWN. Requires a NetAlertX version exposing the metric; timestamps may be absent until the first successful scan.

```sh
./check_netalertx -H https://netalertx-api.example.org --token-file /etc/nagios4/netalertx.token -m freshness --plugin SNMPDSC --plugin UNIFIAPI -w 1800 -c 2700
```

API reference: https://docs.netalertx.com/API_METRICS/ and https://docs.netalertx.com/REVERSE_PROXY/.

Tests: `python3 -m unittest discover -s tests -v`.
Health, inventory and discovery freshness were validated on a running NetAlertX instance. Freshness requires firmware/server builds exposing the documented metric; older releases do not support it.

## License

GPL-3.0-or-later; see [LICENSE](LICENSE).

## Example Nagios status

![Anonymized Nagios status example](docs/images/nagios-status.png)

*Illustration reconstructed from a hardware or live-monitoring screenshot for privacy; unrelated checks and identifying details were removed.*

## Upstream references

- [NetAlertX upstream project](https://github.com/netalertx/NetAlertX)
