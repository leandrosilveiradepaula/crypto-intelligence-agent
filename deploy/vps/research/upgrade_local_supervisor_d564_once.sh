#!/usr/bin/env bash
# D564: upgrade only the D558 supervisor code; retain old guards and all state.
set -Eeuo pipefail
umask 077
die() { echo "D564_INSTALL_STOP=$1" >&2; exit 65; }
test "$#" = 4 && test "$1" = --confirm-supervisor-code-only || die scope
SHA="$2"; TREE="$3"; HOST="$4"
[[ "$SHA" =~ ^[0-9a-f]{40}$ && "$TREE" =~ ^[0-9a-f]{40}$ ]] || die pin
test "$(id -u)" = 0 && test "$(hostname)" = "$HOST" || die host
BASE=/opt/cia-collection-supervisor
OLD="$BASE/repo"
NEW="$BASE/d564-repo"
OWNER=cia-probe
PY=/home/cia-probe/agent/ws-venv/bin/python
SERVICE=cia-collection-supervisor.service
TIMER=cia-collection-supervisor.timer
DIR="/etc/systemd/system/$SERVICE.d"
DROP="$DIR/92-cia-d564-code-only.conf"
LOCK=/run/cia-collection-supervisor-install.lock
REST_GUARD=/etc/systemd/system/cia-j1-rest-hourly.service.d/93-cia-collection-supervisor.conf
ROT_GUARD=/etc/systemd/system/cia-j1-n50-ws-rotate.service.d/93-cia-collection-supervisor.conf
STAGE=
PAUSED=0
ARMED=0
COMMITTED=0
mkdir -m 0700 "$LOCK" || die installer_busy
cleanup() {
  rc=$?
  trap - EXIT
  if (( ARMED==1 && COMMITTED==0 )); then
    rm -f -- "$DROP"
    systemctl daemon-reload || true
    echo D564_ROLLBACK_CODE_RETAINED >&2
  fi
  if (( PAUSED==1 )); then
    systemctl start "$TIMER" || echo D564_TIMER_RESTORE_REQUIRES_REVIEW >&2
  fi
  if [ -n "$STAGE" ]; then rm -rf -- "$STAGE"; fi
  rmdir "$LOCK" || true
  exit "$rc"
}
trap cleanup EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM
quiet() {
  test -z "$(systemctl list-units --type=service --state=active,activating,deactivating \
    --no-legend --plain "$SERVICE" 'cia-j3-research@*.service' \
    'cia-j3-history-*.service' cia-post-collection.service cia-j1-n50-ws.service \
    cia-j1-n50-ws-rotate.service cia-j1-rest-hourly.service cia-j1-n50-managed.service)" &&
  test "$(systemctl is-active cia-j1-n50-ws.timer)" = active &&
  test "$(systemctl is-active cia-j1-n50-ws-rotate.timer)" = active &&
  test "$(systemctl show -P Result cia-j1-n50-ws.service)" = success &&
  test "$(systemctl show -P ActiveState cia-j1-rest-hourly.timer)" = inactive
}
safe_window() {
  local minute
  minute="$(date -u +%M)"
  minute=$((10#$minute))
  # Avoid :01 rotation, :12 replay check, :18/:36 acquisition, and next close.
  (( (minute>=5 && minute<=8) || (minute>=42 && minute<=49) ))
}
root_path() {
  local p="$1" mode
  test -e "$p" && test ! -L "$p" && test "$(stat -c %u "$p")" = 0 || die unsafe_path
  mode="$(stat -c %a "$p")"
  (( (8#$mode & 022)==0 )) || die unsafe_mode
}
for p in /opt "$BASE" "$OLD" "$OLD/.git" "$BASE/activated" /etc/systemd/system "$REST_GUARD" "$ROT_GUARD"; do root_path "$p"; done
test "$(git -C "$OLD" rev-parse HEAD)" = 940b9f742463498406e7ebe2425814f1f711ddd8 &&
  test "$(git -C "$OLD" rev-parse HEAD^{tree})" = bd543ebe39fc4be816d2c64f808a8aa37021e2ff &&
  test -z "$(GIT_OPTIONAL_LOCKS=0 git -C "$OLD" status --porcelain --untracked-files=no)" || die old_pin
for p in "$NEW" "$DROP"; do test ! -e "$p" && test ! -L "$p" || die existing_installation; done
test "$(systemctl show -P WorkingDirectory "$SERVICE")" = "$OLD" &&
  test -z "$(systemctl show -P DropInPaths "$SERVICE")" &&
  test "$(systemctl show -P User "$SERVICE")" = "$OWNER" &&
  test "$(systemctl show -P UnitFileState "$TIMER")" = enabled &&
  test "$(systemctl is-active "$TIMER")" = active || die existing_unit_contract
case "$(systemctl show -P ExecStart "$SERVICE")" in
  *"argv[]=$PY -I -B $OLD/scripts/run_j3_local_supervisor_d558.py tick ; ignore_errors=no ;"*) ;;
  *) die old_command ;;
esac
GUARDS_BEFORE="$(sha256sum "$REST_GUARD" "$ROT_GUARD")"
export GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null GIT_TERMINAL_PROMPT=0
STAGE="$(mktemp -d "$BASE/.d564-stage-XXXXXXXX")"
git init --quiet "$STAGE/repo"
git -C "$STAGE/repo" remote add origin https://github.com/leandrosilveiradepaula/crypto-intelligence-agent.git
git -C "$STAGE/repo" fetch --quiet --depth 1 --no-tags origin "$SHA"
git -C "$STAGE/repo" -c core.hooksPath=/dev/null checkout --quiet --detach FETCH_HEAD
test "$(git -C "$STAGE/repo" rev-parse HEAD)" = "$SHA" &&
  test "$(git -C "$STAGE/repo" rev-parse HEAD^{tree})" = "$TREE" || die new_pin
chmod -R a+rX,go-w "$STAGE/repo"
mv "$STAGE/repo" "$NEW"
state_digest() {
  runuser -u "$OWNER" -- "$PY" -I -B -c '
import sys,hashlib
sys.path.insert(0,sys.argv[1])
from scripts.run_j3_local_supervisor_d558 import read_state
s=read_state()
if s.mode=="inflight": raise SystemExit(65)
print(hashlib.sha256(s.encode()).hexdigest())
' "$1"
}
# Targeted tests use the staged code, only fixtures, no market data or services.
runuser -u "$OWNER" -- /bin/bash -c \
  'cd "$1"; export PYTHONDONTWRITEBYTECODE=1; "$2" -B -m unittest discover -s tests -p test_j3_local_supervisor_d558.py -q' _ "$NEW" "$PY"
safe_window && quiet || die installation_window_or_competing_service
test "$(systemctl is-active "$TIMER")" = active || die timer_changed
PAUSED=1
systemctl stop "$TIMER"
quiet && safe_window || die became_busy
BEFORE="$(state_digest "$OLD")"
test "$BEFORE" = "$(state_digest "$NEW")" || die state_compatibility
if [ ! -e "$DIR" ]; then install -d -m 0755 "$DIR"; fi
root_path "$DIR"
test ! -e "$DROP" && test ! -L "$DROP" || die override_exists
ARMED=1
( set -o noclobber
  printf '[Service]\nWorkingDirectory=%s\nExecStart=\nExecStart=%s -I -B %s/scripts/run_j3_local_supervisor_d558.py tick\n' \
    "$NEW" "$PY" "$NEW" > "$DROP"
)
chmod 0644 "$DROP"
systemd-analyze verify "/etc/systemd/system/$SERVICE" "/etc/systemd/system/$TIMER"
systemctl daemon-reload
test "$(systemctl show -P WorkingDirectory "$SERVICE")" = "$NEW" &&
  test "$(systemctl show -P DropInPaths "$SERVICE")" = "$DROP" || die override_contract
case "$(systemctl show -P ExecStart "$SERVICE")" in
  *"argv[]=$PY -I -B $NEW/scripts/run_j3_local_supervisor_d558.py tick ; ignore_errors=no ;"*) ;;
  *) die new_command ;;
esac
test "$GUARDS_BEFORE" = "$(sha256sum "$REST_GUARD" "$ROT_GUARD")" &&
  test "$BEFORE" = "$(state_digest "$NEW")" || die state_or_guards_changed
quiet && safe_window || die became_busy
systemctl start "$TIMER"
test "$(systemctl is-active "$TIMER")" = active &&
  test "$(systemctl show -P UnitFileState "$TIMER")" = enabled || die timer_restore
PAUSED=0
COMMITTED=1
echo D564_SUPERVISOR_CODE_UPGRADE=PASS
echo D564_STATE_AND_J1_GUARDS_PRESERVED=YES
echo D564_NO_MARKET_GET_DURING_INSTALL=YES
echo "D564_REVIEWED_SHA=$SHA"
systemctl show "$TIMER" -p ActiveState,UnitFileState,NextElapseUSecRealtime
