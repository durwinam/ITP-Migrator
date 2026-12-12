# Changelog

## 1.5.7
- Release version promoted from development builds to stable version `v1.5.7`.
- Reworked Persian, English and Russian README files with project overview, installation menu, migration scope, security notes and quick-install command.
- Added ITP-Migrator repository and Telegram links to project documentation.
- Updated in-panel repository links and set the in-panel footer copyright to `Durwinam` only.
- Updated application version and frontend cache-busting markers to `1.5.7`.

# Changelog

## 1.5.6-dev
- Fix panel access URLs: use the detected public IPv4 and HTTP when SSL is not configured; never direct remote browsers to 127.0.0.1.
- Improve public IPv4 detection for direct-IP and NAT-based VPS deployments.
- Normalize migrated loopback-only UVICORN_HOST to 0.0.0.0 so the panel can accept external connections.
- Update the post-migration guide with firewall, Docker bind, NAT, and HTTP security checks.


## 1.5.5-dev
- Rotate to a new random HTTP port on every install/update unless an explicit port is supplied; this prevents legacy port 6000 from being silently retained.
- Make the interactive port prompt default to the newly selected random port, not the previous systemd port.
- Keep the selected port synchronized across systemd environment, Uvicorn command, local health check, and printed browser URL.
- Print an explicit release marker and verified listening port in the final installation summary.
- Ask interactively for the public IP/hostname if automatic public-IP discovery fails; never fabricate a public URL from a private interface.

## 1.5.4-dev
- Updated diagnostics to use the exact token path and configured systemd port instead of assuming port 6000.
- Fresh installs choose an available random HTTP port instead of defaulting to 6000; existing installs retain their configured port during updates.
- Hardened port bind retry and secret-path self-tests.
