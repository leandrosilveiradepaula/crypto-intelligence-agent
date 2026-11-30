#!/usr/bin/env bash
# D557: one bounded administrative job, reusing integrated D556/D384/D554.
# No daemon, cron, persistent scheduler, new permissions, or order execution.
# The operator has reviewed the exact prior failure and authorized PAPER only.
PRODUCT_SHA=6c1b0b23cc5bfdd9874b9a13d8fa35a937407eec
PRODUCT_TREE=9616cc2ca12deeeb0e43df5741b87ac5fdedba81
RECOVERY_SHA=c21a5d2c1b79c6ca93bd0f82553a5ae924174ad2
RECOVERY_TREE=2d96eec8b6e0b2474552fbc03ff3e3b45438d51c
J1_PIN=507e698bcf7ffbf55afd5b30bfa5a9f1e6ee900f
RUN_SHA=189e5ba522e4c08d00802eab1c597d20a97f843afe7e4c356fd171473bb84727
UNIT_SHA=76184f338e6bcf6a9053ebab5740ff00a4680d0c0c68f454cff48342a947b2af
PLAN_SHA=bb9a1bf5e8f69ad82f4d10f230245cdd9651d7c582ce9f6ea9a9b67256e84616
PERMIT_SHA=fef140c374a72686668323a40168c28dfa1d6f654fdeba14a99863d41daf0954
OWNER=cia-probe
BASE=/home/cia-probe/agent
PY="$BASE/ws-venv/bin/python"
HISTORY="$BASE/d528-history-20261124"
STATE="$BASE/j1-n50-ws-epochs/active"
EPOCHS="$BASE/j1-n50-ws-epochs"
LOCK="$BASE/d539-history.lock"
RESEARCH=/opt/cia-j3-research
UNIT=/etc/systemd/system/cia-j3-research@.service
TRADE=cia-j3-research@campaign-trade-5m-365.service
MARK=cia-j3-research@campaign-mark-5m-365.service
REST=cia-j1-rest-hourly.timer
WS=cia-j1-n50-ws.timer
ROT=cia-j1-n50-ws-rotate.timer
WSS=cia-j1-n50-ws.service
ROOT_PY=/usr/bin/python3
STAGE=
REST_PAUSED=0
PAPER_PREFLIGHT=0

die() { printf 'D557_STOP=%s\n' "$1" >&2; exit 65; }
clock() { date -u +%s; }
state() { systemctl show -P "$2" "$1"; }
wait_until() {
  local delta
  delta=$(( $1 - $(clock) ))
  if (( delta > 0 )); then sleep "$delta"; fi
}
timing_ok() {
  local now="$1" target="$2" stopped="$3"
  [[ "$now" =~ ^[1-9][0-9]{9}$ && "$target" =~ ^[1-9][0-9]{9}$ &&
     "$stopped" =~ ^[1-9][0-9]{9}$ ]] || return 1
  (( now >= stopped+86400 && target>now+30 && target<=now+3600 &&
     target%3600>=65 && target%3600<=85 ))
}
restore_rest() {
  if (( REST_PAUSED == 1 )); then
    systemctl start "$REST" &&
      test "$(state "$REST" ActiveState)" = active &&
      test "$(state "$REST" UnitFileState)" = enabled || return 1
    REST_PAUSED=0
  fi
}
cleanup() {
  local rc=$?
  trap - EXIT
  if ! restore_rest; then
    echo D557_FALLBACK_RESTORE_FAILED >&2
    rc=75
  fi
  if [ -n "$STAGE" ]; then rm -rf -- "$STAGE"; fi
  exit "$rc"
}
root_controlled() {
  local mode
  test -e "$1" && test ! -L "$1" && test "$(stat -c %u "$1")" = 0 || return 1
  mode="$(stat -c %a "$1")"
  (( (8#$mode & 022)==0 ))
}
research_idle() {
  local active
  active="$(systemctl list-units --type=service --state=active,activating,deactivating \
    --no-legend --plain 'cia-j3-research@*.service' 'cia-j3-history-*.service')" || return 1
  test -z "$active"
}
history_gate() {
  local item exit_time tracked
  for item in /opt "$RESEARCH" "$RESEARCH/repo" "$RESEARCH/repo/.git" "$RESEARCH/run.sh" "$UNIT"; do
    root_controlled "$item" || return 1
  done
  tracked="$(GIT_OPTIONAL_LOCKS=0 git -C "$RESEARCH/repo" status --porcelain --untracked-files=no)" || return 1
  test "$(git -C "$RESEARCH/repo" rev-parse HEAD)" = "$PRODUCT_SHA" &&
    test "$(git -C "$RESEARCH/repo" rev-parse HEAD^{tree})" = "$PRODUCT_TREE" &&
    test -z "$tracked" &&
    test "$(sha256sum "$RESEARCH/run.sh" | cut -d ' ' -f 1)" = "$RUN_SHA" &&
    test "$(sha256sum "$UNIT" | cut -d ' ' -f 1)" = "$UNIT_SHA" &&
    research_idle &&
    test "$(state "$TRADE" ActiveState)" = failed &&
    test "$(state "$TRADE" Result)" = exit-code &&
    test "$(state "$TRADE" ExecMainStatus)" = 1 &&
    test "$(state "$MARK" ActiveState)" = inactive || return 1
  exit_time="$(date -u -d "$(state "$TRADE" ExecMainExitTimestamp)" +%s)" || return 1
  test "$exit_time" = "$LAST_STOP" && (( $(clock) >= LAST_STOP+86400 )) || return 1
  journalctl -u "$TRADE" --since "@$((LAST_STOP-60))" --until "@$((LAST_STOP+1))" \
    --grep '"kind":"d546_campaign_final"' --lines=1 --no-pager -o cat |
    "$ROOT_PY" -I -c '
import json,sys
d=json.load(sys.stdin)
assert d["kind"]=="d546_campaign_final" and d["status"]=="campaign_stopped"
assert d["dataset"]=="trade-5m" and d["requested_days"]==365
assert d["plan_sha256"]==sys.argv[1]
assert d["failure_code"]=="provider_rate_limit_no_retry" and d["provider_retcode"]==10006
assert d["automatic_retry"] is False and d["completed_pages_preserved"] is True
assert d["orders_sent"] is False
' "$PLAN_SHA" || return 1
  journalctl -u cia-j3-research@coverage-365.service --grep '"dataset":"trade-5m"' \
    --lines=1 --no-pager -o cat | "$ROOT_PY" -I -c '
import json,sys
d=json.load(sys.stdin)
assert d["requested_days"]==365 and d["dataset"]=="trade-5m" and d["public_gets"]==0
assert d["saved_candles"]==2646760 and d["expected_candles"]==5245798
assert d["missing_candles"]==2599038
' || return 1
  owner_cmd -m scripts.manage_j3_acquisition_permit_d551 --directory "$HISTORY" \
    --expected-plan-sha256 "$PLAN_SHA" | "$ROOT_PY" -I -c '
import json,sys
d=json.load(sys.stdin)
assert d["status"]=="inspected" and d["acquisition_window_open"] is True
assert d["permit_present"] is True and d["plan_modified"] is False and d["public_gets"]==0
assert d["acquisition_permit_sha256"]==sys.argv[1]
' "$PERMIT_SHA"
}
quiescent() {
  local unit
  for unit in "$@"; do
    case "$(state "$unit" ActiveState)" in failed|inactive) ;; *) return 1;; esac
    test "$(state "$unit" MainPID)" = 0 && test "$(state "$unit" ControlPID)" = 0 || return 1
  done
}
j1_before() {
  local unit code tracked
  test "$(state "$REST" ActiveState)" = active &&
    test "$(state "$REST" UnitFileState)" = enabled &&
    test "$(state "$REST" Persistent)" = no || return 1
  for unit in "$WS" "$ROT" cia-j1-n50-managed.timer; do
    test "$(state "$unit" ActiveState)" = inactive &&
      test "$(state "$unit" UnitFileState)" = disabled || return 1
  done
  quiescent cia-j1-rest-hourly.service "$WSS" cia-j1-n50-ws-rotate.service \
    cia-j1-n50-managed.service || return 1
  code="$(state "$WSS" WorkingDirectory)" || return 1
  tracked="$(runuser -u "$OWNER" -- git -C "$code" status --porcelain)" || return 1
  test "$code" = "$(state cia-j1-n50-ws-rotate.service WorkingDirectory)" &&
    test "$(state "$WSS" User)" = "$OWNER" &&
    test "$(runuser -u "$OWNER" -- git -C "$code" rev-parse HEAD)" = "$J1_PIN" &&
    test -z "$tracked" &&
    test "$(timedatectl show -p NTPSynchronized --value)" = yes
}
owner_cmd() (
  cd "$STAGE/repo"
  runuser -u "$OWNER" -- env PYTHONDONTWRITEBYTECODE=1 "$PY" -B "$@"
)
stage_source() {
  export GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null GIT_TERMINAL_PROMPT=0
  STAGE="$(mktemp -d /var/tmp/cia-d557-XXXXXXXX)"
  git init --quiet "$STAGE/repo"
  git -C "$STAGE/repo" remote add origin https://github.com/leandrosilveiradepaula/crypto-intelligence-agent.git
  git -C "$STAGE/repo" fetch --quiet --depth 1 --no-tags origin "$RECOVERY_SHA"
  git -C "$STAGE/repo" -c core.hooksPath=/dev/null checkout --quiet --detach FETCH_HEAD
  test "$(git -C "$STAGE/repo" rev-parse HEAD)" = "$RECOVERY_SHA" &&
    test "$(git -C "$STAGE/repo" rev-parse HEAD^{tree})" = "$RECOVERY_TREE" || die source_pin
  chmod -R a+rX,go-w "$STAGE/repo"
  chmod 0755 "$STAGE"
}
read_prior_claim() {
  owner_cmd -c '
from pathlib import Path
import hashlib,sys,time
from crypto_intelligence_agent.j1_n50_ws_epoch_rotation import _read_bytes,load_active_n50_ws_epoch
from scripts.rotate_j1_n50_ws_epoch_once import _reviewed_prior_claim,_RECOVERY_PREFIX,_ATTEMPT_PREFIX
home=Path(sys.argv[1])
old=_read_bytes(home)
now=time.time_ns()//1000000
original=home/(_ATTEMPT_PREFIX+old["pointer_sha256"][:24]+".claim")
recovery=home/(_RECOVERY_PREFIX+old["pointer_sha256"][:24]+".claim")
assert not recovery.exists() and not recovery.is_symlink()
assert _reviewed_prior_claim(original,old=old,now=now,expected_sha=sys.argv[2],not_before=int(sys.argv[3]))
assert load_active_n50_ws_epoch(state_directory=home,current_at_ms=now,allow_private_pointer_read=True).status=="active_n50_ws_epoch_read_abstain"
print("D557_PRIOR_CLAIM_VALIDATED")
' "$STATE" "$CLAIM_SHA" "$(( (LAST_STOP+86400)*1000 ))"
}
close_ok() {
  local hour="$1"
  test "$(state "$WS" ActiveState)" = active &&
    test "$(state "$ROT" ActiveState)" = active &&
    test "$(state "$REST" ActiveState)" = inactive &&
    test "$(state "$WSS" Result)" = success &&
    test "$(state "$WSS" ExecMainStatus)" = 0 || return 1
  journalctl -u "$WSS" --since "@$((hour-120))" \
    --grep '"status":"ws_owner_hour_50_observed_local_only"' --lines=1 --no-pager -o cat |
    "$ROOT_PY" -I -c '
import json,re,sys
d=json.load(sys.stdin)
assert d["status"]=="ws_owner_hour_50_observed_local_only"
assert d["utc_closed_hour_end_ms"]==int(sys.argv[1])*1000
assert d["confirmed_contracts"]==d["expected_contracts"]==50 and d["missing_contracts"]==0
assert d["orders_sent"] is False and re.fullmatch("[0-9a-f]{64}",d["hour_evidence_sha256"])
' "$hour" 2>/dev/null
}
recover_once() {
  local report rc=0
  read_prior_claim || die prior_claim_invalid
  history_gate && j1_before || die changed_preflight
  REST_PAUSED=1
  systemctl stop "$REST"
  test "$(state "$REST" ActiveState)" = inactive &&
    quiescent cia-j1-rest-hourly.service "$WSS" cia-j1-n50-ws-rotate.service \
      cia-j1-n50-managed.service && research_idle || die competing_collector
  wait_until "$TARGET"
  (( $(clock)%3600>=60 && $(clock)%3600<=100 )) || die missed_causal_window
  report="$(owner_cmd -m scripts.rotate_j1_n50_ws_epoch_once \
    --state-directory "$STATE" --epoch-root "$EPOCHS" \
    --allow-private-rotation --allow-public-network --confirm-region-and-personal-research \
    --allow-private-manifest-write --allow-private-ws-cache-write \
    --reviewed-recovery-claim-sha256 "$CLAIM_SHA" --recovery-not-before-ms "$(( (LAST_STOP+86400)*1000 ))" \
    --confirm-owner-reviewed-recovery)" || rc=$?
  printf '%s\n' "$report"
  test "$rc" = 0 || die reviewed_rotation_failed_no_retry
  "$ROOT_PY" -I -c '
import json,sys
d=json.load(sys.stdin)
assert d["status"]=="n50_ws_epoch_rotation_complete" and d["new_epoch_activated"] is True
assert d["reviewed_recovery"] is True and d["prior_rotation_claim_preserved"] is True
assert d["old_epoch_preserved"] is True and d["orders_sent"] is False
assert d["rank_network_requests"]>0 and d["metadata_network_requests"]>0
' <<<"$report" || die no_new_epoch_no_retry
  echo D557_NEW_EPOCH=PASS
  # Restore the original fallback before entering D384's independently guarded cutover.
  wait_until "$(( TARGET/3600*3600+185 ))"
  restore_rest || die fallback_restore_failed
  j1_before || die D384_precheck_changed
  bash "$STAGE/repo/deploy/vps/recover_j1_n50_ws_d384_failed_state_once.sh" "$J1_PIN" ||
    die D384_cutover_failed
  echo D557_J1_TIMERS=PASS_AWAIT_REAL_CLOSE
}
finish_work() {
  local hour="$1" paper_rc=0
  wait_until "$hour"
  while ! close_ok "$hour"; do
    (( $(clock)<hour+210 )) || die fresh_50_of_50_close_not_observed
    sleep 10
  done
  echo D557_J1_REAL_CLOSE=PASS_50_OF_50
  if (( PAPER_PREFLIGHT == 1 )); then
    bash "$STAGE/repo/deploy/vps/research/owner_grouped_research_ui_d554_once.sh" \
      "$PRODUCT_SHA" paper --confirm-approved-paper-only || paper_rc=$?
  else
    paper_rc=65
  fi
  echo "D557_PAPER_EXIT=$paper_rc"
  # A local PAPER failure does not invalidate an otherwise healthy J1.
  close_ok "$hour" && history_gate || die final_history_gate_changed
  # The history executor takes its own existing lock; do not keep it across start.
  flock -u 9
  exec 9<&-
  research_idle || die research_became_busy
  systemctl start --no-block "$TRADE"
  echo D557_HISTORY_START_REQUEST=ACCEPTED
  systemctl show "$TRADE" -p ActiveState,SubState,Result,ExecMainStartTimestamp,ExecMainStatus
  echo D557_NO_LIVE_ORDERS=YES
  if (( paper_rc != 0 )); then exit 75; fi
}
main() {
  set -Eeuo pipefail
  umask 077
  test "$#" = 5 && test "$1" = --confirm-reviewed-j1-paper-history || die explicit_scope_required
  test "$(id -u)" = 0 && test "$(hostname)" = "$2" || die host_or_admin_mismatch
  export CIA_D554_EXPECT_HOST="$2"
  TARGET="$3"; LAST_STOP="$4"; CLAIM_SHA="$5"
  [[ "$CLAIM_SHA" =~ ^[0-9a-f]{64}$ ]] || die invalid_claim
  timing_ok "$(clock)" "$TARGET" "$LAST_STOP" || die invalid_schedule_or_cooldown
  trap cleanup EXIT
  trap 'exit 129' HUP
  trap 'exit 130' INT
  trap 'exit 143' TERM
  stage_source
  history_gate && j1_before && read_prior_claim || die initial_preflight_failed
  if bash "$STAGE/repo/deploy/vps/research/owner_grouped_research_ui_d554_once.sh" "$PRODUCT_SHA" preflight; then
    PAPER_PREFLIGHT=1
  else
    echo D557_PAPER_PREFLIGHT=DEFERRED
  fi
  test -f "$LOCK" && test ! -L "$LOCK" &&
    test "$(stat -c %u "$LOCK")" = "$(id -u "$OWNER")" &&
    test "$(stat -c %a "$LOCK")" = 600 || die unsafe_history_lock
  exec 9<"$LOCK"
  flock -n -x 9 || die history_lock_busy
  history_gate && j1_before || die preflight_changed_before_wait
  (( $(clock)<TARGET-25 )) || die schedule_missed_before_wait
  echo "D557_SCHEDULED_RECOVERY_UTC=$(date -u -d "@$TARGET" +%FT%TZ)"
  wait_until "$((TARGET-25))"
  recover_once
  finish_work "$((TARGET/3600*3600+3600))"
}
if [ "${BASH_SOURCE[0]}" = "$0" ]; then main "$@"; fi
