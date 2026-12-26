# ITP-Migrator web access diagnosis (1.5.9)

The installer now treats the random port as a candidate, not a reservation. It checks the real HTTP listener after systemd starts and retries with a new random port only when the journal confirms `EADDRINUSE` / address-in-use. The final printed port is the port parsed back from the systemd ExecStart and validated by the live health endpoint.

The secret URL is generated from the exact persistent token file used by the running service. The install self-test requests `/<token>/`, checks that the `itp_migrator_session` cookie equals that exact token, fetches the JavaScript/CSS assets, and parses `/api/info` as JSON. If token rollback is needed, the service is restarted after restoring the token file so the process cache cannot retain a stale token.

Public IP detection uses multiple external IPv4 sources and validates the returned address. It deliberately does not use the first `hostname -I` address because that can be a private Docker or LAN address. If public IP detection is unavailable, the installer prints a URL template rather than presenting a private address as public; set `ITP_MIGRATOR_PUBLIC_HOST` to the server's public IP or DNS name to make the output exact. The migrated PasarGuard dashboard URL is now generated as `http://PUBLIC_IP:UVICORN_PORT/DASHBOARD_PATH/` when no certificate is configured; it no longer sends remote browsers to `127.0.0.1`. The migration merge also repairs a loopback-only `UVICORN_HOST` to `0.0.0.0`.

If the local self-test passes but the public URL does not open, allow inbound TCP on the printed port in the VPS provider firewall/security group. UFW rules inside Ubuntu cannot open a provider-level firewall. Run `sudo bash scripts/diagnose_web.sh` for diagnostics.

Do not share the secret access URL or token. Updating ITP-Migrator rotates the token and invalidates the previous URL.
