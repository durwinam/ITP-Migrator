"""Remove real orphan rows from a plain-SQL pg_dump, driven by the dump's own FKs."""
from __future__ import annotations

import re
from pathlib import Path

_FK = re.compile(
    r'ADD CONSTRAINT \S+ FOREIGN KEY \("?(\w+)"?\) REFERENCES (?:public\.)?"?(\w+)"?\("?(\w+)"?\)(.*);'
)
_ALTER = re.compile(r'^ALTER TABLE (?:ONLY )?(?:public\.)?"?(\w+)"?')
_COPY = re.compile(r'^COPY (?:public\.)?"?(\w+)"? \((.*)\) FROM stdin;')
# NO ACTION refs are only dropped for link/history tables; core rows are never deleted.
_DROPPABLE = re.compile(r"(_association|_logs|_usages|_stats|_reminders)$")
_NULL = "\\N"


def _copy_rows(path: Path):
    """Yield (line, table, columns); table is None outside COPY data."""
    table, cols = None, []
    with open(path, encoding="utf-8", errors="surrogateescape", newline="\n") as fh:
        for line in fh:
            if table is None:
                yield line, None, cols
                m = _COPY.match(line)
                if m:
                    table = m.group(1)
                    cols = [c.strip().strip('"') for c in m.group(2).split(",")]
            elif line.rstrip("\r\n") == "\\.":
                table = None
                yield line, None, cols
            else:
                yield line, table, cols


def _foreign_keys(path: Path):
    fks, child = [], None
    for line, table, _ in _copy_rows(path):
        if table:
            continue
        a = _ALTER.match(line)
        if a:
            child = a.group(1)
        m = _FK.search(line)
        if m and child:
            fks.append((child, m.group(1), m.group(2), m.group(3), m.group(4).upper()))
    return fks


def prune_pg_dump(src: Path, dest: Path) -> dict[str, int]:
    """Write a consistent copy of ``src`` to ``dest``. Returns {table.column: rows fixed}."""
    src, dest = Path(src), Path(dest)
    fks = _foreign_keys(src)
    stats: dict[str, int] = {}
    current = src
    temps = [dest.with_name(dest.name + ".a"), dest.with_name(dest.name + ".b")]
    for round_no in range(8):  # repeat until cascades settle
        keys = {(p, pc): set() for _, _, p, pc, _ in fks}
        seen = set()
        for line, table, cols in _copy_rows(current):
            if table:
                vals = line.rstrip("\r\n").split("\t")
                for (p, pc), found in keys.items():
                    if p == table and pc in cols:
                        seen.add((p, pc))
                        found.add(vals[cols.index(pc)])
        changed = False
        out = temps[round_no % 2]
        with open(out, "w", encoding="utf-8", errors="surrogateescape", newline="\n") as fh:
            for line, table, cols in _copy_rows(current):
                if table:
                    body = line.rstrip("\r\n")
                    vals = body.split("\t")
                    drop = dirty = False
                    for child, col, p, pc, action in fks:
                        if child != table or col not in cols or (p, pc) not in seen:
                            continue
                        i = cols.index(col)
                        if vals[i] == _NULL or vals[i] in keys[(p, pc)]:
                            continue
                        if "SET NULL" in action:
                            vals[i] = _NULL
                            dirty = True
                        elif "ON DELETE CASCADE" in action or _DROPPABLE.search(table):
                            drop = True
                        else:
                            continue
                        stats[f"{table}.{col}"] = stats.get(f"{table}.{col}", 0) + 1
                        changed = True
                        if drop:
                            break
                    if drop:
                        continue
                    if dirty:
                        line = "\t".join(vals) + line[len(body):]
                fh.write(line)
        current = out
        if not changed:
            break
    current.replace(dest)
    for t in temps:
        t.unlink(missing_ok=True)
    return stats
