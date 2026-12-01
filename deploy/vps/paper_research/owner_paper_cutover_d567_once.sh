#!/usr/bin/env bash
# D567: publish only already-integrated D566 PAPER code.
# Never stop/restart the motor: its existing Restart=always rolls the lease.
# No change to acquisition, annual research, profile, ledger, credentials or access.
set -Eeuo pipefail
umask 077
die() { printf 'D567_STOP=%s\n' "$1" >&2; exit 65; }
test "$#" = 2 || die explicit_scope_and_host
case "$1" in --preflight-only|--confirm-paper-code-only) ;; *) die scope ;; esac
MODE="$1"
test "$(id -u)" = 0 && test "$(hostname)" = "$2" || die host
PRODUCT_SHA=c055105fe841b6dfa820d79f5bfaea6607e8ada3
PRODUCT_TREE=f211839dfffd443cec4ea8fdd28301f2ea16f313
OLD_MOTOR_SHA=6c1b0b23cc5bfdd9874b9a13d8fa35a937407eec
OLD_PANEL_SHA=b3878dc93a75949d9565f7f392c700fdcaaacfc3
OLD_PANEL_TREE=4640691eae959079d03c5d2cc7155005b85aac68
OWNER=cia-probe
BASE=/home/cia-probe/agent
PY="$BASE/ws-venv/bin/python"
ROOT_PY=/usr/bin/python3
POLICY="$BASE/d487-profile-20261123/strategy.json"
PAPER="$BASE/d487-profile-20261123/paper_live"
HISTORY="$BASE/d495-resident-20261123/j2"
ROOT=/opt/cia-paper-product
NEW="$ROOT/d566-repo"
OLD_PANEL=/opt/cia-post-collection/repo
MOTOR=cia-paper-research-d498.service
PANEL=cia-paper-config-d498.service
MDIR="/etc/systemd/system/$MOTOR.d"
PDIR="/etc/systemd/system/$PANEL.d"
MDROP="$MDIR/94-cia-d567-code-only.conf"
PDROP="$PDIR/94-cia-d567-code-only.conf"
LOCK=/run/cia-paper-d519-cutover.lock
PANEL_STOPPED=0
PANEL_ARMED=0
MOTOR_ARMED=0
RELEASED=0
LOCK_IN=
MOTOR_PID=
MOTOR_START=
OLD_MOTOR=
STAGE=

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
    *' ; ignore_errors=no') printf '%s\n' "$identity" ;;
    *) return 1 ;;
  esac
}
root_directory() {
  local mode
  test -d "$1" && test ! -L "$1" && test "$(stat -c %u "$1")" = 0 || return 1
  mode="$(stat -c %a "$1")"
  [[ "$mode" =~ ^[0-7]{3,4}$ ]] && (( (8#$mode & 022)==0 ))
}
root_pin() {
  root_directory "$1" && root_directory "$1/.git" &&
  test "$(git -C "$1" rev-parse HEAD)" = "$2" &&
  test "$(git -C "$1" rev-parse HEAD^{tree})" = "$3" &&
  test -z "$(GIT_OPTIONAL_LOCKS=0 git -C "$1" status --porcelain)"
}
motor_same() {
  test -n "$MOTOR_PID" &&
  test "$(systemctl show -P MainPID "$MOTOR")" = "$MOTOR_PID" &&
  test "$(systemctl show -P ExecMainStartTimestampMonotonic "$MOTOR")" = "$MOTOR_START" &&
  test "$(systemctl is-active "$MOTOR")" = active &&
  test "$(readlink -f "/proc/$MOTOR_PID/cwd")" = "$OLD_MOTOR"
}
new_drop() {
  local target="$1" kind="$2" temp
  case "$kind" in panel|motor) ;; *) return 1 ;; esac
  test ! -e "$target" && test ! -L "$target" || return 1
  # Publish complete bytes atomically without replacing an existing override.
  temp="$(mktemp "$(dirname -- "$target")/.d567-drop-XXXXXXXX")" || return 1
  if ! printf '[Service]\nWorkingDirectory=%s\n' "$NEW" > "$temp" ||
     ! chmod 0644 "$temp" || ! ln -T -- "$temp" "$target"; then
    rm -f -- "$temp"
    return 1
  fi
  if [ "$kind" = panel ]; then PANEL_ARMED=1; else MOTOR_ARMED=1; fi
  rm -f -- "$temp"
}
own_drop() {
  test -f "$1" && test ! -L "$1" &&
    test "$(stat -c %u "$1")" = 0 &&
    cmp -s "$1" <(printf '[Service]\nWorkingDirectory=%s\n' "$NEW")
}
finish() {
  local rc="$?"
  trap - EXIT
  if (( RELEASED==0 && (PANEL_STOPPED==1 || MOTOR_ARMED==1) )); then
    # Once the motor could have used new code, never downgrade its ledger reader
    # automatically. An uncertain process transition requires owner review.
    if (( MOTOR_ARMED==1 )) && ! motor_same; then
      echo D567_ROLLBACK=REVIEW_REQUIRED_MOTOR_MAY_HAVE_ROLLED >&2
    else
      local safe=1
      if (( MOTOR_ARMED==1 )); then
        if own_drop "$MDROP"; then rm -f -- "$MDROP" || safe=0; else safe=0; fi
      fi
      if (( PANEL_ARMED==1 )); then
        if own_drop "$PDROP"; then
          systemctl stop "$PANEL" || safe=0
          rm -f -- "$PDROP" || safe=0
        else safe=0
        fi
      fi
      if (( safe==1 )); then
        systemctl daemon-reload || safe=0
        if test "$(systemctl show -P WorkingDirectory "$PANEL")" = "$OLD_PANEL" &&
           test "$(systemctl show -P WorkingDirectory "$MOTOR")" = "$OLD_MOTOR"; then
          systemctl start "$PANEL" || safe=0
          test "$(systemctl is-active "$PANEL")" = active || safe=0
        else safe=0
        fi
      fi
      if (( safe==1 )); then
        echo D567_ROLLBACK=PANEL_RESTORED_MOTOR_NOT_RESTARTED >&2
      else
        echo D567_ROLLBACK=REVIEW_REQUIRED >&2
      fi
    fi
  fi
  if [ -n "$LOCK_IN" ]; then exec {LOCK_IN}>&- || true; fi
  rmdir "$LOCK" || true
  exit "$rc"
}
mkdir -m 0700 "$LOCK" || die another_cutover
trap finish EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM

timers_ready() {
  local u
  for u in cia-j1-n50-ws.timer cia-j1-n50-ws-rotate.timer cia-collection-supervisor.timer cia-post-collection.timer; do
    test "$(systemctl is-active "$u")" = active || return 1
  done
  test "$(systemctl show -P ActiveState cia-j1-rest-hourly.timer)" = inactive
}
other_config() {
  systemctl cat cia-j1-n50-ws.service cia-j1-n50-ws.timer cia-j1-n50-ws-rotate.service cia-j1-n50-ws-rotate.timer \
    cia-collection-supervisor.service cia-collection-supervisor.timer cia-post-collection.service cia-post-collection.timer |
    sha256sum | cut -d ' ' -f 1
}
paper_gate() {
  local now hour
  timers_ready || return 1
  test "$(systemctl show -P Result cia-j1-n50-ws.service)" = success || return 1
  test "$(systemctl show -P ExecMainStatus cia-j1-n50-ws.service)" = 0 || return 1
  now="$(date -u +%s)"
  hour=$((now/3600*3600))
  journalctl -u cia-j1-n50-ws.service --since "@$((hour-120))" \
    --grep '"status":"ws_owner_hour_50_observed_local_only"' -n 1 --no-pager -o cat |
    "$ROOT_PY" -I -B -c '
import json,re,sys
d=json.load(sys.stdin)
assert d["status"]=="ws_owner_hour_50_observed_local_only"
assert d["utc_closed_hour_end_ms"]==int(sys.argv[1])*1000
assert d["confirmed_contracts"]==d["expected_contracts"]==50
assert d["missing_contracts"]==0 and d["orders_sent"] is False
assert re.fullmatch(r"[0-9a-f]{64}",d["hour_evidence_sha256"])
' "$hour"
}

for path in /opt "$MDIR" "$PDIR" /opt/cia-post-collection; do
  root_directory "$path" || die unsafe_directory
done
root_pin "$OLD_PANEL" "$OLD_PANEL_SHA" "$OLD_PANEL_TREE" || die old_panel_pin
for unit in "$PANEL" "$MOTOR"; do
  test "$(systemctl is-active "$unit")" = active &&
  test "$(systemctl show -P User "$unit")" = "$OWNER" &&
  test "$(systemctl show -P Group "$unit")" = "$OWNER" &&
  test "$(systemctl show -P NeedDaemonReload "$unit")" = no &&
  test "$(systemctl show -P NoNewPrivileges "$unit")" = yes || die service_state
done
OLD_MOTOR="$(systemctl show -P WorkingDirectory "$MOTOR")"
case "$OLD_MOTOR" in "$BASE"/d554-paper-cutover-????????/repo) ;; *) die old_motor_path ;; esac
test "$(runuser -u "$OWNER" -- git -C "$OLD_MOTOR" rev-parse HEAD)" = "$OLD_MOTOR_SHA" || die old_motor_pin
test -z "$(runuser -u "$OWNER" -- env GIT_OPTIONAL_LOCKS=0 git -C "$OLD_MOTOR" status --porcelain --untracked-files=no)" || die old_motor_dirty
test "$(systemctl show -P WorkingDirectory "$PANEL")" = "$OLD_PANEL" || die old_panel_path
test "$(systemctl show -P DropInPaths "$MOTOR")" = "$MDIR/90-cia-d507-pinned.conf $MDIR/91-cia-d515-pinned.conf $MDIR/92-cia-d554-pinned.conf" || die motor_overrides
test "$(systemctl show -P DropInPaths "$PANEL")" = "$PDIR/90-cia-d507-pinned.conf $PDIR/91-cia-d515-pinned.conf $PDIR/92-cia-d554-pinned.conf $PDIR/93-cia-d561-panel-only.conf" || die panel_overrides
for file in "$MDROP" "$PDROP"; do test ! -e "$file" && test ! -L "$file" || die existing_override; done
test "$(systemctl show -P Restart "$MOTOR")" = always || die motor_rollover_not_configured
test "$(systemctl show -P MemoryMax "$MOTOR")" = 671088640 &&
test "$(systemctl show -P MemoryMax "$PANEL")" = 201326592 || die memory_limits
MOTOR_EXEC="$(exec_identity "$MOTOR")" || die motor_command
PANEL_EXEC="$(exec_identity "$PANEL")" || die panel_command
MOTOR_ARGS="$PY -m scripts.run_j2_j4_public_paper_resident_d453 --j2-directory $HISTORY --paper-directory $PAPER --policy-file $POLICY --lease-seconds 3590 --public-ws-sessions 3 --pause-seconds 1 --max-cycles 1 --auto-capture-rest-warmup --paper-demo-ignore-book-depth --allow-public-network --allow-public-websocket --confirm-personal-readonly-research --confirm-region-eligible --confirm-public-data-rights --enable-hypothetical-paper-cycle"
PANEL_ARGS="$PY -m scripts.serve_paper_profile_lab_d487 --enable-owner-paper-profile --policy-file $POLICY --historical-directory $HISTORY --paper-session-directory $PAPER --demo-position-directory $BASE/d482-demo-20261123/paper --annual-report-directory $BASE/d541-research-results"
test "$MOTOR_EXEC" = "{ path=$PY ; argv[]=$MOTOR_ARGS ; ignore_errors=no" || die motor_command_changed
test "$PANEL_EXEC" = "{ path=$PY ; argv[]=$PANEL_ARGS ; ignore_errors=no" || die panel_command_changed
timers_ready || die timers
OTHER_CONFIG="$(other_config)" || die other_config

# Root-controlled new checkout. This is a GitHub download, never a market GET.
if [ ! -e "$ROOT" ] && [ ! -L "$ROOT" ]; then mkdir -m 0755 "$ROOT"; fi
root_directory "$ROOT" || die staging_root
if [ ! -e "$NEW" ] && [ ! -L "$NEW" ]; then
  STAGE="$(mktemp -d "$ROOT/.d567-stage-XXXXXXXX")"
  (
    umask 022
    export GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null GIT_TERMINAL_PROMPT=0
    git -C "$STAGE" -c core.hooksPath=/dev/null init --quiet
    git -C "$STAGE" -c core.hooksPath=/dev/null fetch --quiet --depth 1 --no-tags \
      https://github.com/leandrosilveiradepaula/crypto-intelligence-agent.git "$PRODUCT_SHA"
    git -C "$STAGE" -c core.hooksPath=/dev/null checkout --quiet --detach FETCH_HEAD
  )
  root_pin "$STAGE" "$PRODUCT_SHA" "$PRODUCT_TREE" || die staged_product_pin
  chmod 0755 "$STAGE"
  mv -T --no-clobber "$STAGE" "$NEW"
  test ! -e "$STAGE" || die stage_not_published
fi
root_pin "$NEW" "$PRODUCT_SHA" "$PRODUCT_TREE" || die product_pin

owner_preflight() {
  (cd "$NEW"; runuser -u "$OWNER" -- env PYTHONPATH="$NEW" PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 \
    "$PY" -B -m scripts.preflight_paper_owner_d505 --paper-directory "$PAPER" --policy-file "$POLICY") |
    "$ROOT_PY" -I -B -c '
import json,sys
s=json.load(sys.stdin)
assert s["status"]=="private_owner_paper_readback_consistent"
assert s["current_session_open_positions"]==0
assert s["orders_sent"] is False and s["read_only"] is True
print("D567_OWNER_PREFLIGHT=PASS")
'
}
panel_snapshot() {
  "$ROOT_PY" -I -B - "$1" <<'PY'
import hashlib,json,re,sys
from urllib.request import build_opener,ProxyHandler
from urllib.error import HTTPError
o=build_opener(ProxyHandler({}))
def get(path,codes=(200,)):
    try:
        with o.open("http://127.0.0.1:8766"+path,timeout=8) as r:
            code,raw=r.status,r.read(2_000_001)
    except HTTPError as e:
        code,raw=e.code,e.read(2_000_001)
    if code not in codes or not 1<=len(raw)<=2_000_000:
        raise ValueError("HTTP contract")
    return code,raw
def load(path,codes=(200,)):
    code,raw=get(path,codes)
    return code,json.loads(raw)
_,s=load("/api/paper-session")
_,p=load("/api/profile")
_,h=load("/api/paper-history?offset=0&limit=25")
_,j=load("/api/combination-research")
_,a=load("/api/annual-research/1h")
assert s["status"]=="paper_journal_readback" and s["orders_sent"] is False
assert s["live_trading_authorized"] is False
assert s["open_position_count"]==0 and s["position_count"]==s["closed_position_count"]>=1
assert s["intents_more_available"] is False
assert s["intent_count"]==len(s["intents"])
assert all(x["status"] in ("FILLED","CANCELLED","REJECTED") for x in s["intents"])
assert h["orders_sent"] is False and h["position_count"]==s["position_count"]
assert p["orders_sent"] is False and p["applies_to"]=="future_paper_sessions_only"
assert re.fullmatch(r"[0-9a-f]{64}",p["revision"]) and not p["paper"].get("runner_trailing")
assert j["status"]=="idle" and j["orders_sent"] is False and j["profile_modified"] is False
assert a["status"]=="annual_report_available" and a["resolution"]=="1h"
assert a["scenario_count"]==len(a["rows"])==240 and len(a["paired_exit_comparisons"])==600
assert a["source_report_sha256"]=="1ccb050707cf76c680cdf94ca747dcef5f61c5c8224990ad3b695e84f8c0942d"
assert a["orders_sent"] is False and a["profile_modified"] is False
assert a["out_of_sample_results_validated"] is False
annual=[a["source_report_sha256"]]
for kind in ("5m","comparison"):
    code,d=load("/api/annual-research/"+kind,(200,503))
    assert d["orders_sent"] is False
    if code==503:
        assert d["status"]=="annual_report_unavailable"
        annual.append(None)
    else:
        assert d["scenario_count"]==len(d["rows"])==240
        assert d["profile_modified"] is False and d["out_of_sample_results_validated"] is False
        keys=("source_report_sha256",) if kind=="5m" else ("hourly_report_sha256","five_minute_report_sha256")
        assert all(re.fullmatch(r"[0-9a-f]{64}",d[k]) for k in keys)
        annual.append([d[k] for k in keys])
if sys.argv[1]=="after":
    _,f=load("/api/paper-decision-funnel")
    assert f["orders_sent"] is False and f["schema_version"]=="d509-paper-decision-funnel-v1"
    assert "cohort_join_server_lag_seen" in f["paper_event_counts"]
    assert "cohort_preparation_attempted" in f["paper_event_counts"]
    _,html=get("/")
    assert all(x in html for x in (b'p-trailing-enabled',b'lab-add',b'matrix-resolution',b'exit-allocation-preview',b'annual-pairs'))
# Digest used locally only. No private rows, policy or account details printed.
stable={"revision":p["revision"],"positions":s["position_count"],
        "intents":s["intents"],"scorecard":s["paper_scorecard"],"annual":annual}
print(hashlib.sha256(json.dumps(stable,sort_keys=True,separators=(",",":")).encode()).hexdigest())
PY
}
owner_preflight || die owner_readback
panel_snapshot before >/dev/null || die panel_initial_readback
echo D567_STAGED_PREFLIGHT=PASS
echo "D567_PRODUCT_SHA=$PRODUCT_SHA"
if [ "$MODE" = --preflight-only ]; then
  echo D567_SERVICES_CHANGED=NO
  exit 0
fi

# No new backtest or profile save should be requested by the operator during
# this short release. Profile lock blocks saves, not new in-memory jobs.
paper_gate || die J1_gate
test "$(systemctl show -P ActiveState cia-collection-supervisor.service)" = inactive &&
test "$(systemctl show -P ActiveState cia-post-collection.service)" = inactive || die history_or_annual_active
coproc PROFILE_LOCK {
  cd "$NEW"
  runuser -u "$OWNER" -- env PYTHONPATH="$NEW" PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 \
    "$PY" -B -u -c '
import sys
from pathlib import Path
from crypto_intelligence_agent.paper_profile_d487 import _owner_lock,_private_directory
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
BEFORE="$(panel_snapshot before)" || die final_readback
MOTOR_PID="$(systemctl show -P MainPID "$MOTOR")"
MOTOR_START="$(systemctl show -P ExecMainStartTimestampMonotonic "$MOTOR")"
[[ "$MOTOR_PID" =~ ^[1-9][0-9]*$ && "$MOTOR_START" =~ ^[1-9][0-9]*$ ]] || die process_identity
motor_same || die motor_transition
PANEL_STOPPED=1
systemctl stop "$PANEL"
new_drop "$PDROP" panel || die panel_drop
systemctl daemon-reload
test "$(systemctl show -P WorkingDirectory "$PANEL")" = "$NEW" &&
test "$(exec_identity "$PANEL")" = "$PANEL_EXEC" &&
test "$(systemctl show -P MemoryMax "$PANEL")" = 201326592 || die panel_config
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
kill -0 "$LOCK_PID" && motor_same || die motor_transition_or_profile_lock
test "$(other_config)" = "$OTHER_CONFIG" && timers_ready || die other_units_changed
test "$(panel_snapshot after)" = "$BEFORE" || die final_paper_changed
echo D567_PANEL_READBACK=PASS
# Only the next natural motor lease uses the new directory.
new_drop "$MDROP" motor || die motor_drop
systemctl daemon-reload
test "$(systemctl show -P WorkingDirectory "$MOTOR")" = "$NEW" &&
test "$(exec_identity "$MOTOR")" = "$MOTOR_EXEC" &&
test "$(systemctl show -P Restart "$MOTOR")" = always &&
test "$(systemctl show -P MemoryMax "$MOTOR")" = 671088640 || die motor_config
test "$(other_config)" = "$OTHER_CONFIG" && timers_ready || die other_units_changed
test "$(systemctl is-active "$PANEL")" = active || die panel_inactive
kill -0 "$LOCK_PID" || die profile_lock_lost
if motor_same; then
  echo D567_MOTOR=NEXT_NATURAL_LEASE
else
  CURRENT_PID="$(systemctl show -P MainPID "$MOTOR")"
  [[ "$CURRENT_PID" =~ ^[1-9][0-9]*$ ]] &&
    test "$(systemctl is-active "$MOTOR")" = active &&
    test "$(readlink -f "/proc/$CURRENT_PID/cwd")" = "$NEW" || die motor_transition_uncertain
  echo D567_MOTOR=NATURAL_ROLLOVER_OBSERVED
fi
RELEASED=1
echo "D567_OLD_MOTOR_PID=$MOTOR_PID"
echo "D567_OLD_MOTOR_START_MONOTONIC=$MOTOR_START"
echo D567_CODE_ONLY_RELEASE=PASS
echo D567_PROFILE_AND_LEDGER_NOT_REPLACED=YES
echo D567_MOTOR_NOT_RESTARTED_BY_INSTALLER=YES
echo D567_ACQUISITION_AND_ANNUAL_UNCHANGED=YES
echo D567_ORDERS_SENT=NO
