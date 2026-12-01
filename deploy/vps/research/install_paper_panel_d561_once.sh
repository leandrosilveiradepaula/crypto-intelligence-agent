#!/usr/bin/env bash
# D561/D562: only the private PAPER config/readback service; motor stays on D555.
set -Eeuo pipefail
umask 077
die() { printf 'D561_STOP=%s\n' "$1" >&2; exit 65; }
test "$#" = 2 && test "$1" = --confirm-approved-panel-only || die scope
test "$(id -u)" = 0 && test "$(hostname)" = "$2" || die host
PRODUCT_SHA=b3878dc93a75949d9565f7f392c700fdcaaacfc3
PRODUCT_TREE=4640691eae959079d03c5d2cc7155005b85aac68
OLD_SHA=6c1b0b23cc5bfdd9874b9a13d8fa35a937407eec
OWNER=cia-probe
BASE=/home/cia-probe/agent
PY="$BASE/ws-venv/bin/python"
ROOT_PY=/usr/bin/python3
POLICY="$BASE/d487-profile-20261123/strategy.json"
NEW=/opt/cia-post-collection/repo
PANEL=cia-paper-config-d498.service
MOTOR=cia-paper-research-d498.service
DIR="/etc/systemd/system/$PANEL.d"
DROP="$DIR/93-cia-d561-panel-only.conf"
LOCK=/run/cia-paper-d519-cutover.lock
ARMED=0
LOCK_IN=
mkdir -m 0700 "$LOCK" || die another_cutover
finish() {
  rc=$?
  trap - EXIT
  if (( ARMED==1 )); then
    echo D561_ROLLBACK_START >&2
    systemctl stop "$PANEL" || true
    rm -f -- "$DROP"
    systemctl daemon-reload || true
    if [ "$(systemctl show -P WorkingDirectory "$PANEL")" = "$OLD" ]; then
      systemctl start "$PANEL" || true
      systemctl is-active "$PANEL" || true
    else
      echo D561_ROLLBACK_REQUIRES_REVIEW >&2
    fi
  fi
  if [ -n "$LOCK_IN" ]; then exec {LOCK_IN}>&- || true; fi
  rmdir "$LOCK" || true
  exit "$rc"
}
trap finish EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM
paper_gate() {
  test "$(systemctl is-active cia-j1-n50-ws.timer)" = active &&
    test "$(systemctl is-active cia-j1-n50-ws-rotate.timer)" = active &&
    test "$(systemctl show -P Result cia-j1-n50-ws.service)" = success &&
    test "$(systemctl show -P ExecMainStatus cia-j1-n50-ws.service)" = 0 &&
    test "$(systemctl is-active cia-j1-rest-hourly.timer || true)" = inactive || return 1
  # reset-failed or a successful unit exit alone is not a new observed close.
  local now hour
  now="$(date -u +%s)"
  [[ "$now" =~ ^[0-9]+$ ]] || return 1
  hour=$((now/3600*3600))
  journalctl -u cia-j1-n50-ws.service --since "@$((hour-120))" \
    --grep '"status":"ws_owner_hour_50_observed_local_only"' --lines=1 --no-pager -o cat |
    "$ROOT_PY" -I -c '
import json,re,sys
try:
    d=json.load(sys.stdin)
    assert d["status"]=="ws_owner_hour_50_observed_local_only"
    assert d["utc_closed_hour_end_ms"]==int(sys.argv[1])*1000
    assert d["confirmed_contracts"]==d["expected_contracts"]==50
    assert d["missing_contracts"]==0 and d["orders_sent"] is False
    assert re.fullmatch("[0-9a-f]{64}",d["hour_evidence_sha256"])
except (AssertionError,KeyError,ValueError,TypeError):
    sys.exit(1)
' "$hour"
}

for p in /opt /opt/cia-post-collection "$NEW" "$NEW/.git" "$DIR"; do
  test -e "$p" && test ! -L "$p" && test "$(stat -c %u "$p")" = 0 || die unsafe_path
  mode="$(stat -c %a "$p")"
  (( (8#$mode & 022)==0 )) || die unsafe_mode
done
test "$(git -C "$NEW" rev-parse HEAD)" = "$PRODUCT_SHA" &&
  test "$(git -C "$NEW" rev-parse HEAD^{tree})" = "$PRODUCT_TREE" &&
  test -z "$(GIT_OPTIONAL_LOCKS=0 git -C "$NEW" status --porcelain --untracked-files=no)" || die product_pin
test "$(systemctl is-active cia-post-collection.timer)" = active || die offline_timer_not_active
for unit in "$PANEL" "$MOTOR"; do
  test "$(systemctl is-active "$unit")" = active &&
    test "$(systemctl show -P User "$unit")" = "$OWNER" || die service_state
done
OLD="$(systemctl show -P WorkingDirectory "$PANEL")"
case "$OLD" in "$BASE"/d554-paper-cutover-????????/repo) ;; *) die unexpected_panel_path ;; esac
test "$(systemctl show -P WorkingDirectory "$MOTOR")" = "$OLD" || die motor_path
test "$(runuser -u "$OWNER" -- git -C "$OLD" rev-parse HEAD)" = "$OLD_SHA" || die old_pin
test -z "$(runuser -u "$OWNER" -- env GIT_OPTIONAL_LOCKS=0 git -C "$OLD" status --porcelain --untracked-files=no)" || die old_dirty
test "$(systemctl show -P DropInPaths "$PANEL")" = "$DIR/90-cia-d507-pinned.conf $DIR/91-cia-d515-pinned.conf $DIR/92-cia-d554-pinned.conf" || die panel_overrides
test ! -e "$DROP" && test ! -L "$DROP" || die existing_override
test "$(systemctl show -P MemoryMax "$PANEL")" = 201326592 || die memory_limit
PANEL_ARGS="$PY -m scripts.serve_paper_profile_lab_d487 --enable-owner-paper-profile --policy-file $POLICY --historical-directory $BASE/d495-resident-20261123/j2 --paper-session-directory $BASE/d487-profile-20261123/paper_live --demo-position-directory $BASE/d482-demo-20261123/paper --annual-report-directory $BASE/d541-research-results"
# ExecStart includes volatile runtime metadata. Compare the static
# identity, and independently prove the motor configuration/process.
exec_identity() {
  local raw identity
  raw="$(systemctl show -P ExecStart "$1")" || return 1
  case "$raw" in
    '{ path='*' ; argv[]='*' ; ignore_errors='*' ; start_time='*' ; stop_time='*' ; pid='*' ; code='*' ; status='*' }') ;;
    *) return 1 ;;
  esac
  [[ "$raw" != *$'\n'* && "$raw" != *' } {'* ]] || return 1
  identity="${raw%% ; start_time=*}"
  case "$identity" in
    *' ; ignore_errors=no'|*' ; ignore_errors=yes') printf '%s\n' "$identity" ;;
    *) return 1 ;;
  esac
}
motor_config_digest() {
  systemctl cat "$MOTOR" | sha256sum | cut -d ' ' -f 1
}
motor_unchanged() {
  test "$(systemctl is-active "$MOTOR")" = active || die motor_inactive
  test "$(systemctl show -P WorkingDirectory "$MOTOR")" = "$OLD" || die motor_path_changed
  test "$(exec_identity "$MOTOR")" = "$MOTOR_EXEC" || die motor_command_changed
  test "$(motor_config_digest)" = "$MOTOR_CONFIG" || die motor_config_changed
  test "$(systemctl show -P MainPID "$MOTOR")" = "$MOTOR_PID" || die motor_pid_changed
  test "$(systemctl show -P ExecMainStartTimestampMonotonic "$MOTOR")" = "$MOTOR_START" || die motor_start_changed
}
EXEC="$(exec_identity "$PANEL")" || die panel_command_parse
case "$EXEC" in *"argv[]=$PANEL_ARGS ; ignore_errors=no") ;; *) die panel_args ;; esac
MOTOR_EXEC="$(exec_identity "$MOTOR")" || die motor_command_parse
MOTOR_CONFIG="$(motor_config_digest)" || die motor_config_read
[[ "$MOTOR_CONFIG" =~ ^[0-9a-f]{64}$ ]] || die motor_config_digest
MOTOR_PID="$(systemctl show -P MainPID "$MOTOR")"
MOTOR_START="$(systemctl show -P ExecMainStartTimestampMonotonic "$MOTOR")"
[[ "$MOTOR_PID" =~ ^[1-9][0-9]*$ && "$MOTOR_START" =~ ^[1-9][0-9]*$ ]] || die motor_runtime_identity
paper_gate || die J1_gate
panel_snapshot() {
  "$ROOT_PY" -I - "$1" <<'PY'
import json, re, sys
from urllib.request import build_opener, ProxyHandler
from urllib.error import HTTPError
o = build_opener(ProxyHandler({}))
def get(path, expected=200):
    try:
        with o.open("http://127.0.0.1:8766"+path,timeout=8) as r:
            code,raw=r.status,r.read(2_000_001)
    except HTTPError as e:
        code,raw=e.code,e.read(2_000_001)
    except OSError:
        raise SystemExit("D561_HTTP_NOT_READY") from None
    if code!=expected or len(raw)>2_000_000:
        raise ValueError("HTTP contract")
    return raw
def load(path, expected=200):
    return json.loads(get(path,expected))
def require(ok):
    if not ok:
        raise ValueError("panel contract")
session=load("/api/paper-session")
profile=load("/api/profile")
history=load("/api/paper-history?offset=0&limit=25")
job=load("/api/combination-research")
annual=load("/api/annual-research/1h")
require(session["status"]=="paper_journal_readback"
    and session["orders_sent"] is False
    and session["open_position_count"]==0
    and session["closed_position_count"]==session["position_count"]>=1
    and history["orders_sent"] is False
    and history["position_count"]==session["position_count"]
    and profile["orders_sent"] is False
    and profile["applies_to"]=="future_paper_sessions_only"
    and re.fullmatch(r"[0-9a-f]{64}", profile["revision"])
    and job["status"]=="idle" and job["orders_sent"] is False
    and job["profile_modified"] is False
    and annual["orders_sent"] is False
    and annual["profile_modified"] is False
    and annual["scenario_count"]==len(annual["rows"])==240
    and annual["out_of_sample_results_validated"] is False
    and annual["source_report_sha256"]=="1ccb050707cf76c680cdf94ca747dcef5f61c5c8224990ad3b695e84f8c0942d")
for path in ("/api/annual-research/5m","/api/annual-research/comparison"):
    d=load(path,503)
    require(d["status"]=="annual_report_unavailable" and d["orders_sent"] is False)
if sys.argv[1]=="after":
    require(len(annual["paired_exit_comparisons"])==600
        and all("conditional_mean_per_complete_path_quote" in row for row in annual["rows"])
        and b"annual-entry-overview" in get("/")
        and b"annual-pairs" in get("/")
        and b"paper-session-refresh" in get("/")
        and b"showPair" in get("/annual-results.js"))
print(json.dumps({"profile_revision":profile["revision"],
      "position_count":session["position_count"],
      "annual_sha":annual["source_report_sha256"]},sort_keys=True))
PY
}
# No restart if an in-memory research job or position is active.
panel_snapshot before >/dev/null || die initial_panel_readback
# Use the established profile lock to prevent writes during the switch.
coproc PROFILE_LOCK {
  cd "$NEW"
  runuser -u "$OWNER" -- env PYTHONPATH="$NEW" PYTHONDONTWRITEBYTECODE=1 \
    "$PY" -u -c '
import sys
from pathlib import Path
from crypto_intelligence_agent.paper_profile_d487 import _owner_lock, _private_directory
with _owner_lock(_private_directory(Path(sys.argv[1]).parent)):
    print("LOCKED",flush=True)
    sys.stdin.buffer.read(1)
' "$POLICY"
}
LOCK_PID="$PROFILE_LOCK_PID"
LOCK_IN="${PROFILE_LOCK[1]}"
LOCK_OUT="${PROFILE_LOCK[0]}"
read -r -t 10 -u "$LOCK_OUT" locked || die profile_lock
test "$locked" = LOCKED && kill -0 "$LOCK_PID" || die profile_lock
BEFORE="$(panel_snapshot before)" || die final_panel_readback
paper_gate || die J1_gate_changed
test "$(systemctl show -P WorkingDirectory "$PANEL")" = "$OLD" || die panel_changed
motor_unchanged
ARMED=1
systemctl stop "$PANEL"
( set -o noclobber; printf '[Service]\nWorkingDirectory=%s\n' "$NEW" > "$DROP" )
chmod 0644 "$DROP"
systemctl daemon-reload
test "$(systemctl show -P WorkingDirectory "$PANEL")" = "$NEW" &&
  test "$(exec_identity "$PANEL")" = "$EXEC" &&
  test "$(systemctl show -P MemoryMax "$PANEL")" = 201326592 || die panel_override
systemctl start "$PANEL"
READY=0
for attempt in $(seq 1 10); do
  if AFTER="$(panel_snapshot after)" && test "$BEFORE" = "$AFTER"; then
    READY=1
    break
  fi
  sleep 1
done
test "$READY" = 1 || die new_panel_readback
echo D562_PANEL_READBACK=PASS
kill -0 "$LOCK_PID" || die profile_lock_lost
test "$(systemctl is-active "$PANEL")" = active || die panel_inactive_after
test "$(exec_identity "$PANEL")" = "$EXEC" || die panel_command_changed
motor_unchanged
echo D562_MOTOR_COMMAND_CONFIG_PROCESS=UNCHANGED
paper_gate || die J1_gate_after
ARMED=0
echo D561_PANEL_ONLY_RELEASE=PASS
echo D561_ANNUAL_ENDPOINT=PASS_240_SCENARIOS_600_PAIRS
echo D561_PROFILE_AND_LEDGER_PRESERVED=YES
echo D561_MOTOR_UNCHANGED=YES
echo D561_ORDERS_SENT=NO
echo "D561_PANEL_SHA=$PRODUCT_SHA"
