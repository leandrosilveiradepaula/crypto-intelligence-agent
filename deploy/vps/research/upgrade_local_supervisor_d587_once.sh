#!/usr/bin/env bash
# D587: stage/install only reviewed collector code; state recovery is separate.
set -Eeuo pipefail
umask 077
die() { echo "D587_INSTALL_STOP=$1" >&2; exit 65; }
test "$#" = 3 || die scope
MODE="$1"; HOST="$2"; SHA="$3"
case "$MODE" in --preflight-only|--confirm-supervisor-code-only) ;; *) die scope;; esac
test "$SHA" = 8c3048950bbc7ba04a551cf2c73157022a55b049 || die product_pin
TREE=7460188be4c694ecba7ef0e41bfb190e196ec46b
test "$(id -u)" = 0 && test "$(hostname)" = "$HOST" || die host
BASE=/opt/cia-collection-supervisor
OLD="$BASE/d564-repo"
NEW="$BASE/d587-repo"
OWNER=cia-probe
PY=/home/cia-probe/agent/ws-venv/bin/python
SERVICE=cia-collection-supervisor.service
TIMER=cia-collection-supervisor.timer
DIR="/etc/systemd/system/$SERVICE.d"
PRIOR="$DIR/92-cia-d564-code-only.conf"
DROP="$DIR/94-cia-d587-code-only.conf"
LOCK=/run/cia-collection-supervisor-install.lock
REST_GUARD=/etc/systemd/system/cia-j1-rest-hourly.service.d/93-cia-collection-supervisor.conf
ROT_GUARD=/etc/systemd/system/cia-j1-n50-ws-rotate.service.d/93-cia-collection-supervisor.conf
EXPECTED_STATE=3eec19b12456dbb3ed2a56cdc24259ff99ac7a219d3d19526137942abe496145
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
    systemctl daemon-reload || echo D587_ROLLBACK_REQUIRES_REVIEW >&2
  fi
  if (( PAUSED==1 )); then
    systemctl start "$TIMER" || echo D587_TIMER_RESTORE_REQUIRES_REVIEW >&2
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
  (( (minute>=5 && minute<=8) || (minute>=42 && minute<=49) ))
}
root_path() {
  local p="$1" mode
  test -e "$p" && test ! -L "$p" && test "$(stat -c %u "$p")" = 0 || die unsafe_path
  mode="$(stat -c %a "$p")"
  (( (8#$mode & 022)==0 )) || die unsafe_mode
}
pin() {
  local p="$1" sha="$2" tree="$3"
  root_path "$p"; root_path "$p/.git"
  test "$(git -C "$p" rev-parse HEAD)" = "$sha" &&
  test "$(git -C "$p" rev-parse HEAD^{tree})" = "$tree" &&
  test -z "$(GIT_OPTIONAL_LOCKS=0 git -C "$p" status --porcelain --untracked-files=no)" || die checkout_pin
}
for p in /opt "$BASE" "$BASE/activated" /etc/systemd/system "$DIR" "$PRIOR" "$REST_GUARD" "$ROT_GUARD"; do root_path "$p"; done
pin "$OLD" 39db10b61dd320195d63ef4e40ace44a4c0878b9 3f77574de86a303cd0fa8d3ec8c8f6a9d77b581e
test ! -e "$DROP" && test ! -L "$DROP" || die already_installed
test "$(systemctl show -P WorkingDirectory "$SERVICE")" = "$OLD" &&
  test "$(systemctl show -P DropInPaths "$SERVICE")" = "$PRIOR" &&
  test "$(systemctl show -P User "$SERVICE")" = "$OWNER" &&
  test "$(systemctl show -P UnitFileState "$TIMER")" = enabled &&
  test "$(systemctl is-active "$TIMER")" = active || die existing_unit_contract
case "$(systemctl show -P ExecStart "$SERVICE")" in
  *"argv[]=$PY -I -B $OLD/scripts/run_j3_local_supervisor_d558.py tick ; ignore_errors=no ;"*) ;;
  *) die old_command ;;
esac
GUARDS_BEFORE="$(sha256sum "$REST_GUARD" "$ROT_GUARD" "$PRIOR")"
quiet || die competing_service
export GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null GIT_TERMINAL_PROMPT=0
if [ ! -e "$NEW" ] && [ ! -L "$NEW" ]; then
  STAGE="$(mktemp -d "$BASE/.d587-stage-XXXXXXXX")"
  git init --quiet "$STAGE/repo"
  git -C "$STAGE/repo" remote add origin https://github.com/leandrosilveiradepaula/crypto-intelligence-agent.git
  timeout 40 git -C "$STAGE/repo" fetch --quiet --depth 1 --no-tags origin "$SHA"
  git -C "$STAGE/repo" -c core.hooksPath=/dev/null checkout --quiet --detach FETCH_HEAD
  pin "$STAGE/repo" "$SHA" "$TREE"
  chmod -R a+rX,go-w "$STAGE/repo"
  mv "$STAGE/repo" "$NEW"
fi
pin "$NEW" "$SHA" "$TREE"
state_digest() {
  runuser -u "$OWNER" -- "$PY" -I -B -c '
import sys,hashlib
sys.path.insert(0,sys.argv[1])
from scripts.run_j3_local_supervisor_d558 import read_state
s=read_state()
if s.mode!="halted" or s.reason!="unclassified_failure" or not s.block_rest: raise SystemExit(65)
print(hashlib.sha256(s.encode()).hexdigest())
' "$1"
}
test "$(state_digest "$OLD")" = "$EXPECTED_STATE" &&
  test "$(state_digest "$NEW")" = "$EXPECTED_STATE" || die state_not_reviewed
if [ "$MODE" = --preflight-only ]; then
  runuser -u "$OWNER" -- /bin/bash -c \
    'cd "$1"; export PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 PYTHONPATH=tests; "$2" -B -m unittest -q test_j3_history_gap_d587 test_j3_exact_history_d543 test_j3_local_supervisor_d558' _ "$NEW" "$PY"
  echo D587_STAGED_CODE_PREFLIGHT=PASS
  echo D587_SERVICES_CHANGED=NO
  echo D587_STATE_CHANGED=NO
  exit 0
fi
# Coordinator must verify exact CI/review, main ancestry, and product bytes.
# This installation cannot clear the latch or run the recovery CLI.
safe_window && quiet || die installation_window_or_competing_service
PAUSED=1
systemctl stop "$TIMER"
safe_window && quiet || die became_busy
test "$(state_digest "$NEW")" = "$EXPECTED_STATE" || die state_changed
ARMED=1
( set -o noclobber
  printf '[Service]\nWorkingDirectory=%s\nExecStart=\nExecStart=%s -I -B %s/scripts/run_j3_local_supervisor_d558.py tick\n' \
    "$NEW" "$PY" "$NEW" > "$DROP"
)
chmod 0644 "$DROP"
systemd-analyze verify "/etc/systemd/system/$SERVICE" "/etc/systemd/system/$TIMER"
systemctl daemon-reload
test "$(systemctl show -P WorkingDirectory "$SERVICE")" = "$NEW" &&
  test "$(systemctl show -P DropInPaths "$SERVICE")" = "$PRIOR $DROP" || die override_contract
case "$(systemctl show -P ExecStart "$SERVICE")" in
  *"argv[]=$PY -I -B $NEW/scripts/run_j3_local_supervisor_d558.py tick ; ignore_errors=no ;"*) ;;
  *) die new_command ;;
esac
test "$GUARDS_BEFORE" = "$(sha256sum "$REST_GUARD" "$ROT_GUARD" "$PRIOR")" &&
  test "$(state_digest "$NEW")" = "$EXPECTED_STATE" || die state_or_guards_changed
safe_window && quiet || die became_busy
systemctl start "$TIMER"
test "$(systemctl is-active "$TIMER")" = active &&
  test "$(systemctl show -P UnitFileState "$TIMER")" = enabled || die timer_restore
PAUSED=0
COMMITTED=1
echo D587_SUPERVISOR_CODE_UPGRADE=PASS
echo D587_STATE_STILL_HALTED=YES
echo D587_NO_MARKET_GET_DURING_INSTALL=YES
echo "D587_PRODUCT_SHA=$SHA"
