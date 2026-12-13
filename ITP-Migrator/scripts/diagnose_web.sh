#!/usr/bin/env bash
set -Eeuo pipefail
SERVICE="${ITP_MIGRATOR_SERVICE:-${PGP_BRIDGE_SERVICE:-pgp-bridge}}"
STATE_DIR="${ITP_MIGRATOR_STATE_DIR:-${PGP_BRIDGE_STATE_DIR:-/var/lib/pgp-bridge}}"
UNIT="${PGP_BRIDGE_SYSTEMD_DIR:-/etc/systemd/system}/${SERVICE}.service"
PORT="${ITP_MIGRATOR_PORT:-${PGP_BRIDGE_PORT:-}}"
if [[ -z "$PORT" && -f "$UNIT" ]]; then PORT="$(grep -oE -- '--port[ =]+[0-9]+' "$UNIT" | tail -1 | grep -oE '[0-9]+' || true)"; fi
if [[ ! "$PORT" =~ ^[0-9]{1,5}$ ]] || (( 10#$PORT < 1 || 10#$PORT > 65535 )); then
  echo "ERROR: Cannot determine the configured ITP-Migrator port from $UNIT; refusing to guess 6000." >&2
  exit 2
fi
BASE="http://127.0.0.1:${PORT}"
echo "== ITP-Migrator service =="
systemctl --no-pager --full status "$SERVICE" || true
echo "== Configured vs listening port =="
printf 'systemd ExecStart port: %s\n' "$PORT"
ss -ltnp 2>/dev/null | awk -v p=":${PORT}" '$4 ~ (p "$") || $4 ~ (p "[.]" ) {print}' || true
echo "== Local health =="
curl -sS -i --max-time 5 "$BASE/healthz" | head -12 || true
echo "== Exact secret path + session + frontend assets + API =="
if [[ -s "$STATE_DIR/.access_token" ]]; then
  TOKEN="$(tr -d '[:space:]' < "$STATE_DIR/.access_token")"
  if [[ ! "$TOKEN" =~ ^[a-fA-F0-9]{48,128}$ ]]; then echo "ERROR: malformed token file"; exit 3; fi
  COOKIE="$(mktemp)"; trap 'rm -f "$COOKIE"' EXIT
  CODE="$(curl -sS -o /tmp/pgp-bridge-diagnostic.html -w '%{http_code}' -c "$COOKIE" -b "$COOKIE" --max-time 8 "$BASE/$TOKEN/" || true)"
  COOKIE_TOKEN="$(awk '$6=="pgp_bridge_session" {print $7}' "$COOKIE" | tail -1)"
  printf 'Secret-path HTTP: %s\n' "${CODE:-failed}"
  if [[ "$COOKIE_TOKEN" == "$TOKEN" ]]; then echo "Session cookie: MATCH"; else echo "Session cookie: MISMATCH"; fi
  for asset in /static/js/app.js /static/js/wizard-flow.js /static/css/style.css; do
    code="$(curl -sS -o /dev/null -w '%{http_code}' -b "$COOKIE" --max-time 8 "$BASE$asset" || true)"
    printf '%s : HTTP %s\n' "$asset" "${code:-failed}"
  done
  code="$(curl -sS -o /dev/null -w '%{http_code}' -b "$COOKIE" --max-time 12 "$BASE/api/info" || true)"
  printf '/api/info : HTTP %s\n' "${code:-failed}"
else
  echo "Token file missing: $STATE_DIR/.access_token"
fi
echo "== Host firewall =="
if command -v ufw >/dev/null 2>&1; then ufw status verbose || true; else echo "ufw not installed"; fi
if command -v nft >/dev/null 2>&1; then nft list ruleset 2>/dev/null | head -80 || true; fi
echo "== External firewall reminder =="
echo "Local success does not prove public reachability. Allow inbound TCP/${PORT} in the VPS provider firewall/security group."
echo "If local routes succeed but the public URL times out/refuses, the block is outside the ITP-Migrator application."
