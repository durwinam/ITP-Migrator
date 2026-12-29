# ITP-Migrator

**Version:** `v1.5.26`  
Standalone migration and recovery utility for supported IDONT-PANEL migration sources.

<p align="center">
  <a href="README.md">فارسی</a> · <b>English</b> · <a href="README.ru.md">Русский</a>
</p>

ITP-Migrator is derived from **[PGClockMG](https://github.com/Mrclocks/PGClockMG)** by **Mrclocks (Hamidreza Taghizadeh)**. Original components retain their attribution. ITP-Migrator-specific integration and modifications are maintained by **Durwinam**. See `LICENSE` for applicable terms and permissions.

## Quick install

Run on an Ubuntu/Debian server with root privileges:

```bash
sudo bash -c "$(curl -fsSL 'https://raw.githubusercontent.com/durwinam/ITP-Migrator/main/install.sh?v='$(date +%s))"
```

The bootstrap installer downloads the complete source archive from `durwinam/ITP-Migrator` (branch `main`). It supports the repository archive folder name automatically and validates `app/main.py`, `requirements.txt`, and `install.sh` before continuing.

## Install and update

```bash
# Interactive installer
sudo bash install.sh

# Direct install/update
sudo bash install.sh update

# Select a port (optional; otherwise a free random port is selected)
sudo ITP_MIGRATOR_PORT=7010 bash install.sh update

# Remove only the application; persistent state is retained
sudo bash install.sh uninstall
```

## Features

- Migration of supported original PasarGuard backups into an IDONT-PANEL destination.
- Supported migration adapters include Marzban, Sanaei / 3x-ui and Hiddify, subject to adapter coverage.
- Restore Center accepts only archives identified as IDONT-PANEL backups; original PasarGuard backups must use Migration Center.
- All 25 source/target pairings among IDONT-PANEL's supported SQLite, MySQL, MariaDB, PostgreSQL and TimescaleDB engines, including server-database to SQLite conversion.
- Archive and database preflight validation before execution.
- A verified destination safety backup is required before modifying operations.
- Operations are blocked when the safety backup fails or storage is insufficient.
- Automatic rollback is attempted from the verified safety snapshot after a failed operation.
- Independent installer and systemd service; unrelated Panel, Node, database and Faza services are not removed or restarted.

## Adapter scope

| Source | Scope |
|---|---|
| Original PasarGuard | Records and companion files available in the backup, according to its archive structure |
| Marzban | Records supported by the adapter, subject to database type and backup quality |
| Sanaei / 3x-ui | Recognized x-ui schemas, legacy-link compatibility and redirect options |
| Hiddify | Users and legacy-link redirects; complete inbound, proxy and admin migration is not guaranteed |

Node records/settings may be migrated when present in the database backup. Remote Node binaries and services are not installed or replaced; Nodes remain independent.

## Paths and compatibility

The product name is **ITP-Migrator**. The following legacy identifiers are intentionally retained so existing installations can be upgraded without moving data or renaming the systemd unit. They are not the product's display name.

| Item | Default |
|---|---|
| Application directory | `/opt/itp-migrator` |
| Persistent state | `/var/lib/itp-migrator` |
| Safety archive directory | `/var/backups/itp-migrator` |
| Original PasarGuard source | `/opt/pasarguard` |
| IDONT-PANEL destination | `/opt/idontpanel` |
| IDONT-PANEL data | `/var/lib/idontpanel` |
| systemd service | `itp-migrator` |
| Web port | Random free TCP port per install/update unless explicitly selected |

New configuration variables use the `ITP_MIGRATOR_` prefix. Legacy `ITP_MIGRATOR_` variables remain accepted as compatibility fallbacks.

## Web access and security

After installation, the installer prints a URL in this form:

```text
http://PUBLIC-IP:PORT/login
```

The installer prints only the login URL, not the access token. Enter the token from `/var/lib/itp-migrator/.access_token` on the login page and keep it private. The secret-path shortcut remains supported for compatibility; do not share or bookmark token-bearing URLs.

The service listens on `0.0.0.0`. Open the selected TCP port in both the server firewall and VPS provider firewall/security group. If automatic public-IP detection is unavailable, set `ITP_MIGRATOR_PUBLIC_HOST`. The secret URL path is an access credential; keep it private. Default transport is HTTP, so protect public access with HTTPS or a secure tunnel.

## Useful commands

```bash
systemctl status itp-migrator
journalctl -u itp-migrator -f
sudo cat /var/lib/itp-migrator/.access_token
sudo bash install.sh update
```

## Links

- Repository: https://github.com/durwinam/ITP-Migrator
- Installer: https://raw.githubusercontent.com/durwinam/ITP-Migrator/main/install.sh
- Telegram: https://t.me/idontproject
- Upstream project: https://github.com/Mrclocks/PGClockMG

## Attribution and license

**Copyright (c) 2026 Mrclocks — Original PGClockMG components**  
**Copyright (c) 2026 Durwinam — ITP-Migrator-specific modifications**

Original upstream license terms remain applicable to upstream-derived components. See `LICENSE`; do not redistribute unless the required written permission has been obtained.
