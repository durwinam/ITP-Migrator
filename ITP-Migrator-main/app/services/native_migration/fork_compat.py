"""Data that only exists in PasarGuard forks, converted to IDONT-PANEL tables after the generic copy.

PasarGuard "myhosts" keeps per-admin host settings in ``admins.host_preferences`` (JSON):
``{"hosts": {"<host_id>": {"enabled": bool, "priority": int|null, "remark": str|null}}}``.
IDONT-PANEL stores them as rows of ``admin_host_preferences``.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any, Callable

COLUMNS = ["admin_id", "host_id", "custom_remark", "custom_priority", "is_assigned", "is_enabled", "updated_at"]


def _parse(value: Any) -> dict:
    if isinstance(value, (bytes, bytearray)):
        value = value.decode("utf-8", "replace")
    if isinstance(value, str):
        try:
            value = json.loads(value)
        except ValueError:
            return {}
    hosts = value.get("hosts") if isinstance(value, dict) else None
    return hosts if isinstance(hosts, dict) else {}


def convert_fork_host_preferences(reader, writer, stats: dict, log: Callable[[str], None]) -> int:
    source = reader.source_tables()
    if "admins" not in source or "hosts" not in source:
        return 0
    if "host_preferences" not in reader.source_columns("admins"):
        return 0
    target = set(writer.target_columns("admin_host_preferences") or [])
    if not set(COLUMNS) <= target:
        log("Target has no admin_host_preferences table: per-admin host settings were NOT converted")
        return 0
    host_ids = {int(row[0]) for row in reader.fetch_rows("hosts", ["id"])}
    now = datetime.now(timezone.utc).replace(tzinfo=None).isoformat(sep=" ", timespec="seconds")
    done = orphaned = 0
    for admin_id, raw in reader.fetch_rows("admins", ["id", "host_preferences"]):
        for host_id, pref in _parse(raw).items():
            if not str(host_id).isdigit() or int(host_id) not in host_ids or not isinstance(pref, dict):
                orphaned += 1
                continue
            remark, priority = pref.get("remark"), pref.get("priority")
            writer.insert(
                "admin_host_preferences",
                COLUMNS,
                (
                    int(admin_id), int(host_id),
                    str(remark)[:256] if remark else None,
                    int(priority) if isinstance(priority, int) else None,
                    True, bool(pref.get("enabled", True)), now,
                ),
            )
            done += 1
    writer.reset_sequence("admin_host_preferences")
    writer.commit()
    stats["admin_host_preferences"] = stats.get("admin_host_preferences", 0) + done
    log(f"Converted {done} per-admin host preferences ({orphaned} pointed to deleted hosts and were skipped)")
    return done
