# ITP-Migrator

**Version:** `v1.5.7`  
Standalone migration and recovery interface for PasarGuardPro.

ITP-Migrator is derived from **[PGClockMG](https://github.com/Mrclocks/PGClockMG)** by **Mrclocks (Hamidreza Taghizadeh)**. Original components retain their original attribution. ITP-Migrator-specific integration and modifications are maintained by **Durwinam**. See `LICENSE` for applicable terms and permissions.

## Quick install

Run on an Ubuntu/Debian server with root privileges:

```bash
sudo bash -c "$(curl -fsSL 'https://raw.githubusercontent.com/durwinam/ITP-Migrator/main/install.sh?v='$(date +%s))"
```

The command downloads `install.sh`; the script then downloads the complete `main` branch archive and runs the installer from the full source directory. The complete release source must be present on the repository's `main` branch.

## Interactive installer

```bash
sudo bash install.sh
```

Direct install/update:

```bash
sudo bash install.sh update
```

Choose a custom port:

```bash
sudo ITP_MIGRATOR_PORT=7010 bash install.sh update
```

Remove only Bridge (persistent state is retained):

```bash
sudo bash install.sh uninstall
```

## Features

- Migrate original PasarGuard backups into a PasarGuardPro destination.
- Migrate supported Marzban, Sanaei / 3x-ui and Hiddify sources.
- Restore Center accepts only archives positively identified as PasarGuardPro backups.
- Original PasarGuard archives must enter through Migration Center, not direct Restore.
- SQLite, MySQL, MariaDB, PostgreSQL and TimescaleDB are supported where the relevant adapter/restore path supports them.
- Validate archives and database content before execution.
- Require a successfully created and verified destination safety backup before every modifying operation.
- Block operations if the safety backup fails or storage is insufficient.
- Attempt automatic rollback from the verified safety snapshot after a failed operation.
- Independent installer and systemd service; unrelated Panel and Node services are not removed or restarted.

## Adapter scope

| Source | Scope |
|---|---|
| Original PasarGuard | Available database records and companion files in the backup, according to its archive structure |
| Marzban | Records supported by the adapter, subject to database type and backup quality |
| Sanaei / 3x-ui | Known x-ui schemas, legacy-link compatibility and redirect options |
| Hiddify | Users and legacy-link redirect; full inbound, proxy and admin migration is not guaranteed |

Node records/settings may be migrated when present in the database backup. Remote Node binaries and services are not installed or replaced; Nodes remain independent.

## Paths and service

| Item | Default |
|---|---|
| App | `/opt/pgp-bridge` |
| Persistent state | `/var/lib/pgp-bridge` |
| Original PasarGuard source | `/opt/pasarguard` |
| PasarGuardPro destination | `/opt/pasarguardpro` |
| Pro data | `/var/lib/pasarguardpro` |
| systemd service | `pgp-bridge` |
| Web port | A fresh random free TCP port on each install/update unless explicitly selected |

## Web access and security

After installation, the installer prints the exact URL in this form:

```text
http://PUBLIC-IP:PORT/SECRET-TOKEN/
```

The service listens on `0.0.0.0`. Open the selected TCP port in both the server firewall and VPS provider firewall/security group. If public IP detection fails, set `ITP_MIGRATOR_PUBLIC_HOST`. The secret URL path is an access credential; keep it private. Default transport is HTTP, so protect public access with HTTPS or a secure tunnel.

## Useful commands

```bash
systemctl status pgp-bridge
journalctl -u pgp-bridge -f
sudo cat /var/lib/pgp-bridge/.access_token
sudo bash install.sh update
```

## Links

- Repository: https://github.com/durwinam/ITP-Migrator
- Telegram: https://t.me/idontproject
- Upstream project: https://github.com/Mrclocks/PGClockMG

## Attribution and license

**Copyright (c) 2026 Mrclocks — Original PGClockMG components**  
**Copyright (c) 2026 Durwinam — ITP-Migrator-specific modifications**

Original upstream license terms remain applicable to upstream-derived components. See `LICENSE`; do not redistribute unless the required written permission has been obtained.
