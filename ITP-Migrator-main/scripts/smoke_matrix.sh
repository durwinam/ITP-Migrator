#!/usr/bin/env bash
# Focused no-Docker smoke suite for the supported database matrix and SQLite target.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
export PYTHONPATH="${ROOT}${PYTHONPATH:+:$PYTHONPATH}"

python3 -m pytest -q \
  tests/test_cross_db_matrix.py \
  tests/test_sqlite_target.py
