#!/usr/bin/env bash
# ITP-Migrator installer — isolated from Panel, Node, DB and Faza services.
set -Eeuo pipefail
APP_NAME="ITP-Migrator"
APP_VERSION="1.5.26"
VERSION_FILE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/VERSION"
if [[ -f "$VERSION_FILE" ]]; then
  APP_VERSION="$(tr -d '[:space:]' < "$VERSION_FILE")"
fi
SERVICE="itp-migrator"
INSTALL_DIR="${ITP_MIGRATOR_INSTALL_DIR:-/opt/itp-migrator}"
STATE_DIR="${ITP_MIGRATOR_STATE_DIR:-/var/lib/itp-migrator}"
SYSTEMD_DIR="${ITP_MIGRATOR_SYSTEMD_DIR:-/etc/systemd/system}"
UNIT="${SYSTEMD_DIR}/${SERVICE}.service"
BACKUP_ROOT="${ITP_MIGRATOR_CLEAN_BACKUP_DIR:-/var/backups/itp-migrator}"
PORT_OVERRIDE="${ITP_MIGRATOR_PORT:-${PG_MIGRATOR_PORT:-}}"
PORT="${PORT_OVERRIDE:-}"
WEB_PORT="$PORT"
SOURCE_DIR="${ITP_MIGRATOR_SOURCE_PASARGUARD_DIR:-${PG_MIGRATOR_SOURCE_PASARGUARD_DIR:-/opt/pasarguard}}"
TARGET_DIR="${ITP_MIGRATOR_IDONT_PANEL_DIR:-${PG_MIGRATOR_IDONT_PANEL_DIR:-${PG_MIGRATOR_PASARGUARD_DIR:-/opt/idontpanel}}}"
if [[ "$TARGET_DIR" == /opt/idontpanel && ! -e "$TARGET_DIR" && -d /opt/pasarguardpro ]]; then TARGET_DIR=/opt/pasarguardpro; fi
TARGET_DATA="${ITP_MIGRATOR_IDONT_PANEL_DATA:-${PG_MIGRATOR_IDONT_PANEL_DATA:-${PG_MIGRATOR_PASARGUARD_DATA:-/var/lib/idontpanel}}}"
if [[ "$TARGET_DATA" == /var/lib/idontpanel && ! -e "$TARGET_DATA" && -d /var/lib/pasarguardpro ]]; then TARGET_DATA=/var/lib/pasarguardpro; fi
C_RESET='\033[0m'; C_BOLD='\033[1m'; C_CYAN='\033[36m'; C_GREEN='\033[32m'; C_YELLOW='\033[33m'; C_RED='\033[31m'; C_DIM='\033[2m'
log(){ printf '%b\n' "${C_CYAN}[ITP-Migrator]${C_RESET} $*"; }
ok(){ printf '%b\n' "${C_GREEN}[OK]${C_RESET} $*"; }
warn(){ printf '%b\n' "${C_YELLOW}[WARN]${C_RESET} $*"; }
fail(){ printf '%b\n' "${C_RED}[ERROR]${C_RESET} $*" >&2; return 1; }
need_root(){ [[ "${EUID:-$(id -u)}" -eq 0 ]] || { echo "Run as root: sudo bash install.sh" >&2; return 1; }; }
valid_port(){ [[ "${1:-}" =~ ^[0-9]{1,5}$ ]] && ((10#$1 >= 1 && 10#$1 <= 65535)); }
detect_installed_port(){
  local unit="${1:-$UNIT}"
  [[ -f "$unit" ]] || return 0
  grep -oE -- '--port[ =]+[0-9]+' "$unit" | tail -1 | grep -oE '[0-9]+' || true
}
server_ip(){
  # Return a verified public IPv4 (or an explicitly configured public host).
  # Never silently substitute the first hostname -I address: it is often a
  # Docker bridge/private interface and creates a misleading browser URL.
  local candidate="${ITP_MIGRATOR_PUBLIC_HOST:-}" external endpoint
  if [[ -n "$candidate" ]]; then
    if python3 - "$candidate" <<'PYHOST' >/dev/null 2>&1
import ipaddress, re, sys
v=sys.argv[1].strip().strip('[]')
try:
    ipaddress.ip_address(v)
except ValueError:
    if not re.fullmatch(r"(?=.{1,253}$)(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)(?:\.(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?))*", v):
        raise SystemExit(1)
PYHOST
    then printf '%s' "${candidate#[}" | sed 's/]$//'; return 0; fi
    warn "ITP_MIGRATOR_PUBLIC_HOST is invalid; detecting public IP automatically." >&2
  fi
  if command -v curl >/dev/null 2>&1; then
    for endpoint in https://api.ipify.org https://checkip.amazonaws.com https://icanhazip.com https://ifconfig.me/ip; do
      external="$(curl -4fsS --connect-timeout 3 --max-time 5 "$endpoint" 2>/dev/null | tr -d '[:space:]' || true)"
      if python3 - "$external" <<'PYIP' >/dev/null 2>&1
import ipaddress, sys
ip=ipaddress.ip_address(sys.argv[1])
raise SystemExit(0 if isinstance(ip, ipaddress.IPv4Address) and ip.is_global else 1)
PYIP
      then printf '%s' "$external"; return 0; fi
    done
  fi
  return 1
}
url_host(){
  local host="$1"
  if [[ "$host" == *:* ]]; then printf '[%s]' "$host"; else printf '%s' "$host"; fi
}
confirm(){ local answer; read -r -p "${1} [y/N]: " answer || true; [[ "${answer,,}" == y || "${answer,,}" == yes ]]; }
port_available(){
  python3 - "$1" <<'PYPORT'
import socket, sys
s=socket.socket(socket.AF_INET, socket.SOCK_STREAM)
try:
    s.bind(("0.0.0.0", int(sys.argv[1])))
except OSError:
    raise SystemExit(1)
finally:
    s.close()
PYPORT
}
random_free_port(){
  python3 - <<'PYPORT'
import socket
s=socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.bind(("0.0.0.0", 0))
print(s.getsockname()[1])
s.close()
PYPORT
}
choose_port(){
  local input active_port
  # Each install/update gets a freshly selected random port unless the operator
  # explicitly supplies ITP_MIGRATOR_PORT or enters a port at the prompt.
  if [[ -n "$PORT_OVERRIDE" ]]; then
    PORT="$PORT_OVERRIDE"
  elif [[ -n "${PORT:-}" ]]; then
    :
  else
    PORT="$(random_free_port)" || { fail "Could not allocate a random HTTP port."; return 1; }
  fi
  if [[ -t 0 ]]; then
    read -r -p "ITP-Migrator HTTP port [random ${PORT}]: " input || true
    PORT="${input:-$PORT}"
  fi
  valid_port "$PORT" || { fail "Invalid TCP port: $PORT"; return 1; }
  active_port="$(detect_installed_port)"
  if ! port_available "$PORT" && ! { [[ "$PORT" == "$active_port" ]] && systemctl is-active --quiet "$SERVICE" 2>/dev/null; }; then
    warn "Port ${PORT} is occupied by another process; selecting a free random port."
    PORT="$(random_free_port)" || { fail "Could not allocate a free TCP port."; return 1; }
  fi
  WEB_PORT="$PORT"
}
open_firewall(){
  local port="${WEB_PORT:-$PORT}"
  if command -v ufw >/dev/null 2>&1 && ufw status 2>/dev/null | grep -qi 'Status: active'; then
    ufw allow "${port}/tcp" >/dev/null 2>&1 || warn "Could not add UFW rule for ${port}/tcp; configure firewall manually."
  fi
}
wait_ready(){
  local tries=0
  while (( tries < 20 )); do
    if curl -fsS --max-time 2 "http://127.0.0.1:${WEB_PORT}/healthz" >/dev/null 2>&1; then return 0; fi
    tries=$((tries+1)); sleep 1
  done
  return 1
}
port_bind_conflict_since(){
  local since="$1"
  journalctl -u "$SERVICE" --since "$since" --no-pager 2>/dev/null | grep -Eqi 'address already in use|errno 98|error while attempting to bind|[Ee]xists.*bind'
}
set_unit_port(){
  local port="$1"
  valid_port "$port" || return 1
  sed -i -E \
    -e "s/(Environment=ITP_MIGRATOR_PORT=)[0-9]+/\\1${port}/" \
    -e "s/(--port )[0-9]+/\\1${port}/" "$UNIT"
}
verify_web_ready(){
  local token cookie base shell cookie_token api_json unit_port
  token="$(tr -d '[:space:]' < "$STATE_DIR/.access_token")" || return 1
  # Both Python's first-boot token (48 hex chars) and installer tokens (64)
  # are valid; reject whitespace, URL fragments and malformed path values.
  [[ "$token" =~ ^[a-fA-F0-9]{48,128}$ ]] || { warn "Access token file is malformed."; return 1; }
  cookie="$(mktemp)" || return 1
  shell="$(mktemp)" || { rm -f "$cookie"; return 1; }
  api_json="$(mktemp)" || { rm -f "$cookie" "$shell"; return 1; }
  base="http://127.0.0.1:${WEB_PORT}"
  # Test the exact secret-path entry, not /access or query-string fallback.
  if ! curl -fsS --max-time 8 -c "$cookie" -b "$cookie" "$base/$token/" -o "$shell"; then rm -f "$cookie" "$shell" "$api_json"; return 1; fi
  if ! grep -qi '<!doctype html' "$shell" || ! grep -q 'ITP-Migrator' "$shell"; then rm -f "$cookie" "$shell" "$api_json"; return 1; fi
  cookie_token="$(awk '$6=="itp_migrator_session" {print $7}' "$cookie" | tail -1)"
  if [[ "$cookie_token" != "$token" ]]; then warn "Secret path and session cookie token do not match."; rm -f "$cookie" "$shell" "$api_json"; return 1; fi
  for asset in /static/js/app.js /static/js/wizard-flow.js /static/css/style.css; do
    if ! curl -fsS --max-time 8 -b "$cookie" "$base$asset" -o /dev/null; then rm -f "$cookie" "$shell" "$api_json"; return 1; fi
  done
  if ! curl -fsS --max-time 15 -b "$cookie" "$base/api/info" -o "$api_json"; then rm -f "$cookie" "$shell" "$api_json"; return 1; fi
  if ! python3 - "$api_json" <<'PYJSON'
import json, sys
with open(sys.argv[1], encoding='utf-8') as f:
    data=json.load(f)
if not isinstance(data, dict):
    raise SystemExit(1)
PYJSON
  then rm -f "$cookie" "$shell" "$api_json"; return 1; fi
  unit_port="$(detect_installed_port)"
  if [[ "$unit_port" != "$WEB_PORT" ]]; then warn "Systemd port ($unit_port) differs from selected port ($WEB_PORT)."; rm -f "$cookie" "$shell" "$api_json"; return 1; fi
  rm -f "$cookie" "$shell" "$api_json"
  return 0
}
migrate_legacy_layout(){
  # One-time, data-preserving move from retired legacy paths to the
  # ITP-Migrator product paths. Refuse ambiguous dual installations.
  local legacy_install="/opt/pgp-bridge" legacy_state="/var/lib/pgp-bridge"
  local legacy_backup="/var/backups/pgp-bridge" legacy_unit="${SYSTEMD_DIR}/pgp-bridge.service"
  if [[ "$INSTALL_DIR" == "/opt/itp-migrator" && -d "$legacy_install" ]]; then
    if [[ -e "$INSTALL_DIR" ]]; then
      fail "Both legacy and ITP-Migrator application directories exist. Nothing was moved; reconcile them manually first."; return 1
    fi
    systemctl stop pgp-bridge.service 2>/dev/null || true
    mv "$legacy_install" "$INSTALL_DIR" || { fail "Could not move the legacy application directory."; return 1; }
    log "Moved the previous application tree to $INSTALL_DIR (no app data removed)."
  fi
  if [[ "$STATE_DIR" == "/var/lib/itp-migrator" && -d "$legacy_state" ]]; then
    if [[ -e "$STATE_DIR" ]]; then
      fail "Both legacy and ITP-Migrator state directories exist. Nothing was merged or deleted."; return 1
    fi
    mv "$legacy_state" "$STATE_DIR" || { fail "Could not move the legacy persistent state."; return 1; }
    log "Moved the previous persistent state to $STATE_DIR (uploads, token and backups preserved)."
  fi
  if [[ "$BACKUP_ROOT" == "/var/backups/itp-migrator" && -d "$legacy_backup" ]]; then
    if [[ -e "$BACKUP_ROOT" ]]; then
      log "Legacy safety archives remain untouched at $legacy_backup; new archives use $BACKUP_ROOT."
    else
      mv "$legacy_backup" "$BACKUP_ROOT" || { fail "Could not move legacy safety archives."; return 1; }
      log "Moved legacy safety archives to $BACKUP_ROOT."
    fi
  fi
  if [[ -f "$legacy_unit" ]]; then
    systemctl disable --now pgp-bridge.service >/dev/null 2>&1 || true
  fi
}

install_app(){
  need_root || return 1
  migrate_legacy_layout || return 1
  local source stage old
  source="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
  if [[ -n "$PORT_OVERRIDE" ]]; then
    PORT="$PORT_OVERRIDE"
  elif [[ -z "$PORT" ]]; then
    # Rotate legacy/default ports on direct update; only an explicit override
    # or interactive selection keeps a chosen port.
    PORT="$(random_free_port)" || { fail "Could not allocate a random HTTP port."; return 1; }
  fi
  WEB_PORT="$PORT"
  command -v apt-get >/dev/null 2>&1 || { fail "Ubuntu/Debian is required by this installer."; return 1; }
  log "Installing prerequisites for ITP-Migrator only..."
  export DEBIAN_FRONTEND=noninteractive
  apt-get update -y || return 1
  apt-get install -y python3 python3-venv python3-pip rsync ca-certificates curl openssl tar || return 1
  mkdir -p "$INSTALL_DIR" "$STATE_DIR"/{uploads,backups,logs,work,internal} "$SYSTEMD_DIR"
  stage="${INSTALL_DIR}.staging.$$"; old="${INSTALL_DIR}.previous"
  rm -rf "$stage"; mkdir -p "$stage"
  rsync -a --exclude='.git/' --exclude='__pycache__/' --exclude='.pytest_cache/' --exclude='tests/' --exclude='preview.png' "$source/" "$stage/" || { rm -rf "$stage"; return 1; }
  # Persistent state survives ordinary updates; never delete safety archives.
  for item in uploads backups logs work internal .access_token .secret_vault.json .panel_busy .panel_job_incomplete; do
    if [[ -e "$INSTALL_DIR/$item" && ! -e "$STATE_DIR/$item" ]]; then mv "$INSTALL_DIR/$item" "$STATE_DIR/$item"; fi
    rm -rf "$stage/$item"
    [[ ! -e "$STATE_DIR/$item" ]] || ln -s "$STATE_DIR/$item" "$stage/$item"
  done
  if [[ -d "$INSTALL_DIR/.venv" ]]; then cp -a "$INSTALL_DIR/.venv" "$stage/.venv"; else python3 -m venv "$stage/.venv" || { rm -rf "$stage"; return 1; }; fi
  if ! "$stage/.venv/bin/python" -m pip install --upgrade pip wheel || ! "$stage/.venv/bin/python" -m pip install -r "$stage/requirements.txt"; then
    rm -rf "$stage"; fail "Dependency installation failed; active ITP-Migrator release was not replaced."; return 1
  fi
  # Every successful install/update gets a fresh bootstrap token. Keep the
  # previous token only for rollback if service activation fails.
  local token_backup="${STATE_DIR}/.access_token.previous.$$"
  [[ ! -f "$STATE_DIR/.access_token" ]] || cp -p "$STATE_DIR/.access_token" "$token_backup"
  umask 077
  openssl rand -hex 32 > "${STATE_DIR}/.access_token.new" || { rm -rf "$stage"; return 1; }
  chmod 600 "${STATE_DIR}/.access_token.new"
  mv -f "${STATE_DIR}/.access_token.new" "$STATE_DIR/.access_token"
  chown -R root:root "$stage" "$STATE_DIR"; chmod 700 "$STATE_DIR" "$STATE_DIR/internal"
  rm -rf "$old"; [[ ! -d "$INSTALL_DIR" ]] || mv "$INSTALL_DIR" "$old"
  if ! mv "$stage" "$INSTALL_DIR"; then
    [[ ! -d "$old" ]] || mv "$old" "$INSTALL_DIR"
    if [[ -f "$token_backup" ]]; then mv -f "$token_backup" "$STATE_DIR/.access_token"; chmod 600 "$STATE_DIR/.access_token"; fi
    fail "Could not activate staged release; previous token restored."; return 1
  fi
  cat > "$UNIT" <<EOF
[Unit]
Description=ITP-Migrator — Migration & Restore Wizard
After=network-online.target docker.service
Wants=network-online.target

[Service]
Type=simple
User=root
WorkingDirectory=${INSTALL_DIR}
Environment=PYTHONUNBUFFERED=1
Environment=ITP_MIGRATOR_HOME=${STATE_DIR}
Environment=ITP_MIGRATOR_PORT=${WEB_PORT}
Environment=ITP_MIGRATOR_PORT=${WEB_PORT}
Environment=ITP_MIGRATOR_SOURCE_PASARGUARD_DIR=${SOURCE_DIR}
Environment=ITP_MIGRATOR_SOURCE_PASARGUARD_DATA=/var/lib/pasarguard
Environment=ITP_MIGRATOR_IDONT_PANEL_DIR=${TARGET_DIR}
Environment=ITP_MIGRATOR_IDONT_PANEL_DATA=${TARGET_DATA}
Environment=PG_REQUIRE_PRE_RESTORE_BACKUP=1
ExecStart=${INSTALL_DIR}/.venv/bin/python -m uvicorn app.main:app --host 0.0.0.0 --port ${WEB_PORT} --workers 1
Restart=on-failure
RestartSec=3
TimeoutStartSec=90
TimeoutStopSec=30
NoNewPrivileges=true

[Install]
WantedBy=multi-user.target
EOF
  systemctl daemon-reload || return 1
  systemctl enable "$SERVICE" >/dev/null || return 1
  # A port selected by bind(0) is only a reservation hint: after the helper
  # closes its socket another process can claim it. Retry ONLY on an explicit
  # EADDRINUSE log, update the unit and verify the actual listening port.
  local attempt=1 restart_since
  while (( attempt <= 5 )); do
    restart_since="$(date --iso-8601=seconds)"
    systemctl reset-failed "$SERVICE" >/dev/null 2>&1 || true
    systemctl restart "$SERVICE" || true
    if wait_ready; then break; fi
    if port_bind_conflict_since "$restart_since" && (( attempt < 5 )); then
      warn "TCP/${WEB_PORT} was claimed before ITP-Migrator bound it; allocating another random port (attempt $((attempt+1))/5)."
      PORT="$(random_free_port)" || { fail "Could not allocate another random HTTP port."; return 1; }
      WEB_PORT="$PORT"
      set_unit_port "$WEB_PORT" || { fail "Could not update systemd to the replacement port."; return 1; }
      systemctl daemon-reload || return 1
      attempt=$((attempt+1))
      continue
    fi
    break
  done
  if ! wait_ready || ! verify_web_ready; then
    systemctl status "$SERVICE" --no-pager -l || true
    journalctl -u "$SERVICE" -n 50 --no-pager || true
    if [[ -f "$token_backup" ]]; then
      mv -f "$token_backup" "$STATE_DIR/.access_token"; chmod 600 "$STATE_DIR/.access_token"
      # auth.get_token() caches in process; restart after restoring the file or
      # runtime token and on-disk token would diverge until the next reboot.
      systemctl restart "$SERVICE" 2>/dev/null || true
    fi
    fail "ITP-Migrator HTTP/UI self-test failed (port, secret path, exact cookie, assets or API). Previous token restored."; return 1
  fi
  ok "Web UI self-test passed: secret path, session cookie, JS, CSS and /api/info."
  rm -f "$SYSTEMD_DIR/pgp-bridge.service"
  systemctl daemon-reload || true
  rm -f "$token_backup"
  rm -rf "$old"; open_firewall
  ok "${APP_NAME} is installed, enabled and running on 0.0.0.0:${PORT} (HTTP)."
  local public_ip access_token url_ip
  public_ip="$(server_ip || true)"
  access_token="$(tr -d '[:space:]' < "$STATE_DIR/.access_token")"
  [[ "$access_token" =~ ^[a-fA-F0-9]{48,128}$ ]] || { fail "Refusing to print an invalid access token."; return 1; }
  printf '\n============================================================\n'
  printf '  ITP-MIGRATOR WEB PANEL (HTTP) — %s\n' "$APP_VERSION"
  if [[ -n "$public_ip" ]]; then
    url_ip="$(url_host "$public_ip")"
    printf '  EXACT URL: http://%s:%s/%s/\n' "$url_ip" "$WEB_PORT" "$access_token"
  else
    printf '  URL TEMPLATE: http://<PUBLIC_SERVER_IP>:%s/%s/\n' "$WEB_PORT" "$access_token"
    warn "Public IP lookup failed. No private/Docker IP will be misreported as public. Set ITP_MIGRATOR_PUBLIC_HOST and rerun install.sh update to print the exact URL."
  fi
  printf '============================================================\n'
  printf 'Verified listening port: %s\n' "$WEB_PORT"
printf 'Local health: http://127.0.0.1:%s/healthz\n' "$WEB_PORT"
  printf 'Secret path: /%s/\n' "$access_token"
  printf 'Logs: journalctl -u %s -f\n' "$SERVICE"
  printf 'Source PasarGuard: %s\nTarget IDONT-PANEL: %s\n' "$SOURCE_DIR" "$TARGET_DIR"
  warn "Migration safety gate: migration actions stay disabled until a verified Pro safety backup succeeds. This warning does NOT prevent the web page from opening."
  if command -v ufw >/dev/null 2>&1; then
    if ufw status 2>/dev/null | grep -qi 'Status: active'; then
      ok "UFW rule checked for TCP/${PORT}."
    else
      warn "UFW is inactive or unavailable. If the page is unreachable externally, allow TCP/${PORT} in the VPS provider firewall/security group."
    fi
  else
    warn "If the page is unreachable externally, allow TCP/${PORT} in the VPS provider firewall/security group."
  fi
  printf 'Local UI test: curl -I http://127.0.0.1:%s/healthz\n' "$WEB_PORT"
}
clean_install(){
  need_root || return 1
  migrate_legacy_layout || return 1
  local source_dir stamp archive old_install old_state typed
  source_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
  [[ -f "$source_dir/app/main.py" ]] || { fail "Run Clean Install from the extracted ITP-Migrator release directory."; return 1; }
  PORT="${PORT_OVERRIDE:-}"
  WEB_PORT="$PORT"
  stamp="$(date -u +%Y%m%dT%H%M%SZ)"
  archive="${BACKUP_ROOT}/clean-install-${stamp}.tar.gz"
  old_install="${INSTALL_DIR}.clean-previous-${stamp}"
  old_state="${STATE_DIR}.clean-previous-${stamp}"
  echo
  warn "CLEAN INSTALL affects ITP-Migrator ONLY."
  echo "It does NOT modify /opt/idontpanel, /opt/pasarguard, databases, Docker volumes, Nodes or Faza services."
  echo "ITP-Migrator uploads, settings, token, logs and local safety backups will be archived to: ${archive}"
  if [[ -t 0 ]]; then
    read -r -p "Type CLEAN INSTALL to continue: " typed || true
    [[ "$typed" == "CLEAN INSTALL" ]] || { log "Clean Install cancelled."; return 0; }
  else
    [[ "${ITP_MIGRATOR_CLEAN_CONFIRM:-}" == "YES" ]] || { fail "Non-interactive Clean Install requires ITP_MIGRATOR_CLEAN_CONFIRM=YES."; return 1; }
  fi
  mkdir -p "$BACKUP_ROOT"
  if [[ -d "$STATE_DIR" ]]; then
    tar -czf "$archive" -C "$(dirname "$STATE_DIR")" "$(basename "$STATE_DIR")" || { fail "Could not archive ITP-Migrator state; nothing was removed."; return 1; }
    tar -tzf "$archive" >/dev/null || { rm -f "$archive"; fail "ITP-Migrator state archive verification failed; nothing was removed."; return 1; }
    sha256sum "$archive" > "${archive}.sha256"
  fi
  systemctl stop "$SERVICE" 2>/dev/null || true
  [[ ! -d "$INSTALL_DIR" ]] || mv "$INSTALL_DIR" "$old_install"
  [[ ! -d "$STATE_DIR" ]] || mv "$STATE_DIR" "$old_state"
  if ( install_app ); then
    rm -rf "$old_install" "$old_state"
    ok "Clean Install completed. Previous ITP-Migrator state is retained in the verified archive: ${archive}"
    return 0
  fi
  warn "Clean Install failed; restoring the previous ITP-Migrator application and state."
  systemctl stop "$SERVICE" 2>/dev/null || true
  rm -rf "$INSTALL_DIR" "$STATE_DIR"
  [[ ! -d "$old_install" ]] || mv "$old_install" "$INSTALL_DIR"
  [[ ! -d "$old_state" ]] || mv "$old_state" "$STATE_DIR"
  systemctl daemon-reload 2>/dev/null || true
  systemctl restart "$SERVICE" 2>/dev/null || true
  fail "Clean Install failed; previous ITP-Migrator state was restored. See the verified archive: ${archive}"
  return 1
}
uninstall(){
  need_root || return 1
  migrate_legacy_layout || return 1
  echo "This removes only ${SERVICE}, its unit and ${INSTALL_DIR}."
  echo "It preserves ${STATE_DIR}, IDONT-PANEL, original PasarGuard, databases, Nodes and Faza services."
  confirm "Continue?" || { log "Cancelled."; return 0; }
  systemctl disable --now "$SERVICE" 2>/dev/null || true; rm -f "$UNIT" "$SYSTEMD_DIR/pgp-bridge.service"; systemctl daemon-reload; rm -rf "$INSTALL_DIR"
  ok "ITP-Migrator application removed. Persistent state retained at ${STATE_DIR}."
}
status(){ systemctl status "$SERVICE" --no-pager -l || true; }
logs(){ journalctl -u "$SERVICE" -f; }
menu(){
  while true; do
    clear 2>/dev/null || true
    printf '%b\n' "${C_CYAN}${C_BOLD}╔══════════════════════════════════════════════╗${C_RESET}" "${C_CYAN}${C_BOLD}║          ITP-MIGRATOR                ║${C_RESET}" "${C_CYAN}${C_BOLD}╚══════════════════════════════════════════════╝${C_RESET}"
    printf '\n  1) Install / Update ITP-Migrator\n  2) Clean Install ITP-Migrator (verified state backup)\n  3) Change web port and restart\n  4) Service status\n  5) View live logs\n  6) Uninstall ITP-Migrator (keep data)\n  0) Exit\n\n'
    read -r -p "Select an option: " choice || return 0
    case "$choice" in
      1) choose_port && install_app; read -r -p "Press Enter to continue..." _ || true ;;
      2) clean_install; read -r -p "Press Enter to continue..." _ || true ;;
      3) choose_port && install_app; read -r -p "Press Enter to continue..." _ || true ;;
      4) status; read -r -p "Press Enter to continue..." _ || true ;;
      5) logs ;;
      6) uninstall; read -r -p "Press Enter to continue..." _ || true ;;
      0) return 0 ;;
      *) warn "Invalid option."; sleep 1 ;;
    esac
  done
}
bootstrap_release_if_needed(){
  # The documented one-line installer executes this script directly from
  # raw.githubusercontent.com. In that mode only install.sh is present, so
  # fetch the complete matching repository archive before running the real
  # installer from its release directory.
  local script_path="${BASH_SOURCE[0]:-}" script_dir="" tmp archive release_dir rc main_file
  if [[ -n "$script_path" && -f "$script_path" ]]; then
    script_dir="$(cd "$(dirname "$script_path")" && pwd)"
  else
    script_dir="$PWD"
  fi
  if [[ -f "$script_dir/app/main.py" && -f "$script_dir/requirements.txt" ]]; then return 0; fi
  [[ "${ITP_MIGRATOR_BOOTSTRAPPED:-0}" == "1" ]] && { fail "Bootstrap did not find the complete ITP-Migrator source tree."; exit 1; }
  command -v curl >/dev/null 2>&1 || { fail "curl is required for the quick installer."; exit 1; }
  command -v tar >/dev/null 2>&1 || { fail "tar is required for the quick installer."; exit 1; }
  tmp="$(mktemp -d /tmp/itp-migrator-bootstrap.XXXXXX)" || exit 1
  archive="$tmp/itp-migrator-main.tar.gz"
  log "Downloading the complete ITP-Migrator source from durwinam/ITP-Migrator (main)..."
  archive_url="${ITP_MIGRATOR_ARCHIVE_URL:-https://codeload.github.com/durwinam/ITP-Migrator/tar.gz/refs/heads/main}"
  if ! curl -fLsS --retry 3 --connect-timeout 10 "$archive_url" -o "$archive"; then
    # GitHub's archive endpoint is a fallback for environments where codeload is blocked.
    if ! curl -fLsS --retry 2 --connect-timeout 10 "https://github.com/durwinam/ITP-Migrator/archive/refs/heads/main.tar.gz" -o "$archive"; then
      rm -rf "$tmp"; fail "Could not download the ITP-Migrator main-branch archive from GitHub. Check repository visibility and network access."; exit 1
    fi
  fi
  if ! tar -xzf "$archive" -C "$tmp"; then
    rm -rf "$tmp"; fail "The ITP-Migrator GitHub source archive could not be extracted."; exit 1
  fi
  # Do not depend on the archive's top-level directory name: GitHub uses the
  # current repository slug, which may differ from an older archive folder name.
  main_file="$(find "$tmp" -mindepth 2 -maxdepth 6 -type f -path '*/app/main.py' -print -quit)"
  if [[ -n "$main_file" ]]; then release_dir="$(dirname "$(dirname "$main_file")")"; else release_dir=""; fi
  if [[ -z "$release_dir" || ! -f "$release_dir/requirements.txt" || ! -f "$release_dir/install.sh" ]]; then
    echo "[ITP-Migrator] Extracted archive contents:" >&2
    find "$tmp" -maxdepth 3 -type f | head -40 >&2 || true
    rm -rf "$tmp"; fail "The ITP-Migrator main branch archive is missing app/main.py, requirements.txt or install.sh. Upload the complete release source to the repository root."; exit 1
  fi
  if (($#)); then
    if ITP_MIGRATOR_BOOTSTRAPPED=1 bash "$release_dir/install.sh" "$@"; then rc=0; else rc=$?; fi
  else
    if ITP_MIGRATOR_BOOTSTRAPPED=1 bash "$release_dir/install.sh" menu; then rc=0; else rc=$?; fi
  fi
  rm -rf "$tmp"
  exit "$rc"
}

if [[ "${BASH_SOURCE[0]:-}" == "$0" || -z "${BASH_SOURCE[0]:-}" ]]; then
  bootstrap_release_if_needed "$@"
  case "${1:-menu}" in
    install|update) need_root && install_app ;;
    clean-install) clean_install ;;
    uninstall|remove) uninstall ;;
    status) status ;;
    logs) logs ;;
    menu) need_root && menu ;;
    *) echo "Usage: sudo bash install.sh [menu|install|update|clean-install|status|logs|uninstall]"; exit 2 ;;
  esac
fi
