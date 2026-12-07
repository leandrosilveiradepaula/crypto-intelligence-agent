#!/usr/bin/env bash
# D583/E04, D604 and D615: reviewed code-only releases; D615 is motor-only.
# E04 adds D584/D585/D586; the original flat/J1/receipt/rollback gates stay intact.
# No intermediate motor lease required; no stop/restart or forced signal.
# No change to acquisition, annual research, profile, ledger, credentials or access.
set -Eeuo pipefail
umask 077
die() { printf 'D583_STOP=%s\n' "$1" >&2; exit 65; }
test "$#" = 3 || die explicit_scope_host_and_integrated_sha
case "$1" in --preflight-only|--confirm-paper-code-only|--confirm-isolated-paper-code-only|--confirm-panel-code-only|--confirm-motor-code-only) ;; *) die scope ;; esac
MODE="$1"
test "$(id -u)" = 0 && test "$(hostname)" = "$2" || die host
PRODUCT_SHA="$3"
[[ "$PRODUCT_SHA" =~ ^[0-9a-f]{40}$ ]] || die product_sha
# Coordinator must verify the integrated main pin or reviewed maintenance
# pin against its exact tested tree. D614 applies D608 and D613 to D591 only;
# never merge the older maintenance branch wholesale into main.
# D615 supersedes the uninstalled D610/D609 selection; one combined release.
E04=0
D604=0
D615=0
case "$PRODUCT_SHA" in
  93b2eb1e7cff01241d63eadf123e1e1cdb69bde5)
    PRODUCT_TREE=49f2e1d360d7f2fccae4090527c87a88f9982375 ;;
  1b2fce0cbd5c564081fa38a9f8349f2cd4603bb5)
    PRODUCT_TREE=e39f4688730f945f74cc86c469158bdf946d94d8
    E04=1
    # E04 is a reviewed local administrative operation, not a remote queue.
    if [ "$MODE" != --preflight-only ]; then test -t 0 || die local_admin_terminal_required; fi ;;
  e6b43c39a046c612ff2b0402bdaab5291e249bca)
    PRODUCT_TREE=ce4b48d810b59a59369d7aa842339470c46b87e7
    E04=1
    D604=1
    test "$MODE" = --confirm-panel-code-only || die d604_panel_only
    test -t 0 || die local_admin_terminal_required ;;
  c5b71d61f327fdb9cc1ff9740988055263f364e0)
    PRODUCT_TREE=094830723684ed7d4c8177383b692808fa4655ae
    E04=1
    D615=1
    test "$MODE" = --confirm-motor-code-only || die d615_motor_only
    test "$2" = srv1319424 || die host
    test -t 0 || die local_admin_terminal_required ;;
  *) die unreviewed_product_sha ;;
esac
# Independent transactions: panel publication never waits for collectors,
# and a denied motor publication cannot undo a successful panel publication.
case "$MODE" in
  --confirm-isolated-paper-code-only|--confirm-panel-code-only|--confirm-motor-code-only)
    (( E04==1 )) || die isolated_scope_requires_e04 ;;
esac
if [ "$MODE" = --confirm-isolated-paper-code-only ]; then
  panel_rc=0
  motor_rc=0
  bash "$0" --confirm-panel-code-only "$2" "$PRODUCT_SHA" || panel_rc=$?
  bash "$0" --confirm-motor-code-only "$2" "$PRODUCT_SHA" || motor_rc=$?
  echo "D599_PANEL_EXIT=$panel_rc"
  echo "D599_MOTOR_EXIT=$motor_rc"
  echo D599_ORDERS_SENT=NO
  (( panel_rc==0 && motor_rc==0 )) || exit 65
  echo D599_ISOLATED_RELEASE=PASS
  exit 0
fi
ISOLATED_PANEL=0
ISOLATED_MOTOR=0
[ "$MODE" != --confirm-panel-code-only ] || ISOLATED_PANEL=1
[ "$MODE" != --confirm-motor-code-only ] || ISOLATED_MOTOR=1
OLD_MOTOR_SHA=f61cf8c1025857e983d9421f78700ddbf2039fd7
OLD_PANEL_SHA=f61cf8c1025857e983d9421f78700ddbf2039fd7
OLD_PANEL_TREE=dfbb34a070fcf6ad15429eaf0d389eef5faa8e86
OWNER=cia-probe
BASE=/home/cia-probe/agent
PY="$BASE/ws-venv/bin/python"
ROOT_PY=/usr/bin/python3
POLICY="$BASE/d487-profile-20261123/strategy.json"
PAPER="$BASE/d487-profile-20261123/paper_live"
HISTORY="$BASE/d495-resident-20261123/j2"
ROOT=/opt/cia-paper-product
NEW="$ROOT/d582-combined-repo"
OLD_PANEL="$ROOT/d580-combined-repo"
ARCHIVE="$BASE/paper-lab-archives"
LAB_ID=5227b48f94c54b47be2616e880e2b257
LAB_SHA=065edce67b6890b7cab2e9874c9a697f7c33fe838a312951444bee82ac912f06
MOTOR=cia-paper-research-d498.service
PANEL=cia-paper-config-d498.service
MDIR="/etc/systemd/system/$MOTOR.d"
PDIR="/etc/systemd/system/$PANEL.d"
MDROP="$MDIR/99-cia-d583-combined.conf"
PDROP="$PDIR/99-cia-d583-combined.conf"
if (( E04==1 )); then
  NEW="$ROOT/d591-combined-repo"
  MDROP="$MDIR/99-cia-e04-combined.conf"
  PDROP="$PDIR/99-cia-e04-combined.conf"
  # Never select the old D582 intermediate or stack a second 99 override.
  for dir in "$MDIR" "$PDIR"; do
    test ! -e "$dir/99-cia-d583-combined.conf" && test ! -L "$dir/99-cia-d583-combined.conf" || die unexpected_prior_d583_override
  done
fi
if (( D604==1 )); then
  OLD_PANEL_SHA=1b2fce0cbd5c564081fa38a9f8349f2cd4603bb5
  OLD_PANEL_TREE=e39f4688730f945f74cc86c469158bdf946d94d8
  OLD_PANEL="$ROOT/d591-combined-repo"
  NEW="$ROOT/d603-panel-repo"
  PDROP="$PDIR/99-cia-z-d604-panel.conf"
fi
if (( D615==1 )); then
  OLD_MOTOR_SHA=1b2fce0cbd5c564081fa38a9f8349f2cd4603bb5
  OLD_PANEL_SHA="$OLD_MOTOR_SHA"
  OLD_PANEL_TREE=e39f4688730f945f74cc86c469158bdf946d94d8
  OLD_PANEL="$ROOT/d591-combined-repo"
  NEW="$ROOT/d614-motor-repo"
  MDROP="$MDIR/99-cia-z-d615-motor.conf"
fi
LOCK=/run/cia-paper-d519-cutover.lock
PANEL_STOPPED=0
PANEL_ARMED=0
MOTOR_ARMED=0
RELEASED=0
LOCK_IN=
MOTOR_PID=
MOTOR_START=
OLD_MOTOR=
MOTOR_CWD=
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
  test "$(readlink -f "/proc/$MOTOR_PID/cwd")" = "$MOTOR_CWD"
}
new_drop() {
  local target="$1" kind="$2" temp
  case "$kind" in panel|motor) ;; *) return 1 ;; esac
  test ! -e "$target" && test ! -L "$target" || return 1
  # Publish complete bytes atomically without replacing an existing override.
  temp="$(mktemp "$(dirname -- "$target")/.d583-drop-XXXXXXXX")" || return 1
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
    # Publishing the motor override is the rollback boundary. PID/cwd checks
    # cannot atomically exclude a natural rollover between check and removal.
    # Preserve both new code paths after that boundary; require owner review.
    if (( MOTOR_ARMED==1 )) || { (( ISOLATED_PANEL==0 )) && { [ -e "$MDROP" ] || [ -L "$MDROP" ]; }; }; then
      echo D583_ROLLBACK=REVIEW_REQUIRED_MOTOR_MAY_HAVE_ROLLED >&2
    else
      local safe=1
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
           { (( ISOLATED_PANEL==1 )) || test "$(systemctl show -P WorkingDirectory "$MOTOR")" = "$OLD_MOTOR"; }; then
          systemctl start "$PANEL" || safe=0
          test "$(systemctl is-active "$PANEL")" = active || safe=0
        else safe=0
        fi
      fi
      if (( safe==1 )); then
        echo D583_ROLLBACK=PANEL_RESTORED_MOTOR_NOT_RESTARTED >&2
      else
        echo D583_ROLLBACK=REVIEW_REQUIRED >&2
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
  if (( ISOLATED_MOTOR==1 )); then
    # Retain the actual N50 health gate for motor selection, not the
    # independent annual/history timers or active collection status.
    for u in cia-j1-n50-ws.timer cia-j1-n50-ws-rotate.timer; do
      test "$(systemctl is-active "$u")" = active || return 1
    done
    test "$(systemctl show -P ActiveState cia-j1-rest-hourly.timer)" = inactive || return 1
  else
    timers_ready || return 1
  fi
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

for path in /opt "$MDIR" "$PDIR" "$ROOT"; do
  root_directory "$path" || die unsafe_directory
done
root_pin "$OLD_PANEL" "$OLD_PANEL_SHA" "$OLD_PANEL_TREE" || die old_panel_pin
archive_lab() {
  runuser -u "$OWNER" -- "$ROOT_PY" -I -B - "$ARCHIVE" "$LAB_ID" "$LAB_SHA" <<'ARCHIVE_PY'
import base64,hashlib,json,os,re,stat,sys
from pathlib import Path

home=Path(sys.argv[1])
job,digest=sys.argv[2:]
assert os.geteuid()!=0 and re.fullmatch(r"[0-9a-f]{32}",job)
assert re.fullmatch(r"[0-9a-f]{64}",digest)
def digest_of(raw):
    return hashlib.sha256(raw).hexdigest()
dfd=os.open(home,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
try:
    d=os.fstat(dfd)
    assert d.st_uid==os.geteuid() and stat.S_IMODE(d.st_mode)==0o700
    fd=os.open("lab-"+job+".json",os.O_RDONLY|os.O_NOFOLLOW,dir_fd=dfd)
    with os.fdopen(fd,"rb") as f:
        meta=os.fstat(f.fileno())
        assert stat.S_ISREG(meta.st_mode) and stat.S_IMODE(meta.st_mode)==0o600
        assert meta.st_uid==os.geteuid() and meta.st_nlink==1 and 0<meta.st_size<=800000
        raw=f.read(800001)
    assert digest_of(raw)=="888ad4a5ef0e1e4e0dade0a2b7a654be39ba0fe362de09371ed02479f1097b09"
    obj=json.loads(raw)
    assert set(obj)=={"schema","report_sha256","matrix_sha256","report_base64","matrix_base64"}
    assert obj["schema"]=="d569-private-lab-archive-v1" and obj["report_sha256"]==digest
    report=base64.b64decode(obj["report_base64"],validate=True)
    matrix=base64.b64decode(obj["matrix_base64"],validate=True)
    assert digest_of(report)==digest
    assert digest_of(matrix)==obj["matrix_sha256"]
    assert obj["matrix_sha256"]=="6161e2f9357724b2b8b0422f4154cb73ffba0b70755722fd7affbfa553fe4afd"
    state=json.loads(report)
    assert state["job_id"]==job and state["status"]=="completed"
    assert state["orders_sent"] is state["profile_modified"] is False
    assert state["matrix_sha256"]==obj["matrix_sha256"]
    assert state["report"]["manifest"]["matrix_sha256"]==obj["matrix_sha256"]
    print("D583_LAB_ARCHIVE=PASS")
    print("D583_LAB_ARCHIVE_SHA256="+digest_of(raw))
finally:
    os.close(dfd)
ARCHIVE_PY
}
# Scope-specific baseline: no dependency on unrelated service health or
# external reports. Exact prior and selected release identities are retained.
if (( ISOLATED_PANEL==1 || ISOLATED_MOTOR==1 )); then
  MOTOR_ARGS="$PY -m scripts.run_j2_j4_public_paper_resident_d453 --j2-directory $HISTORY --paper-directory $PAPER --policy-file $POLICY --lease-seconds 3590 --public-ws-sessions 3 --pause-seconds 1 --max-cycles 1 --auto-capture-rest-warmup --paper-demo-ignore-book-depth --allow-public-network --allow-public-websocket --confirm-personal-readonly-research --confirm-region-eligible --confirm-public-data-rights --enable-hypothetical-paper-cycle"
  PANEL_ARGS="$PY -m scripts.serve_paper_profile_lab_d487 --enable-owner-paper-profile --policy-file $POLICY --historical-directory $HISTORY --paper-session-directory $PAPER --demo-position-directory $BASE/d482-demo-20261123/paper --annual-report-directory $BASE/d541-research-results"
  if (( ISOLATED_PANEL==1 )); then
    unit="$PANEL"
    drop="$PDROP"
    old_drops="$PDIR/90-cia-d507-pinned.conf $PDIR/91-cia-d515-pinned.conf $PDIR/92-cia-d554-pinned.conf $PDIR/93-cia-d561-panel-only.conf $PDIR/94-cia-d567-code-only.conf $PDIR/95-cia-d569-code-only.conf $PDIR/97-cia-d574-combined.conf $PDIR/98-cia-d581-combined.conf"
    if (( D604==1 )); then old_drops="$old_drops $PDIR/99-cia-e04-combined.conf"; fi
    expected_args="$PANEL_ARGS"
    memory=201326592
  else
    unit="$MOTOR"
    drop="$MDROP"
    old_drops="$MDIR/90-cia-d507-pinned.conf $MDIR/91-cia-d515-pinned.conf $MDIR/92-cia-d554-pinned.conf $MDIR/94-cia-d567-code-only.conf $MDIR/95-cia-d569-code-only.conf $MDIR/97-cia-d574-combined.conf $MDIR/98-cia-d581-combined.conf"
    if (( D615==1 )); then old_drops="$old_drops $MDIR/99-cia-e04-combined.conf"; fi
    expected_args="$MOTOR_ARGS"
    memory=671088640
  fi
  test "$(systemctl is-active "$unit")" = active &&
  test "$(systemctl show -P User "$unit")" = "$OWNER" &&
  test "$(systemctl show -P Group "$unit")" = "$OWNER" &&
  test "$(systemctl show -P NeedDaemonReload "$unit")" = no &&
  test "$(systemctl show -P NoNewPrivileges "$unit")" = yes &&
  test "$(systemctl show -P MemoryMax "$unit")" = "$memory" || die isolated_unit_baseline
  identity="$(exec_identity "$unit")" || die isolated_command
  test "$identity" = "{ path=$PY ; argv[]=$expected_args ; ignore_errors=no" || die isolated_command_changed
  installed_path="$(systemctl show -P WorkingDirectory "$unit")"
  installed_drops="$(systemctl show -P DropInPaths "$unit")"
  if (( ISOLATED_MOTOR==1 )); then
    test "$(systemctl show -P Restart "$MOTOR")" = always || die motor_rollover_not_configured
  fi
  if [ "$installed_path" = "$NEW" ]; then
    root_pin "$NEW" "$PRODUCT_SHA" "$PRODUCT_TREE" &&
      own_drop "$drop" &&
      test "$installed_drops" = "$old_drops $drop" || die isolated_existing_pin
    echo "D599_ALREADY_SELECTED=$unit"
    echo D599_ORDERS_SENT=NO
    exit 0
  fi
  test "$installed_path" = "$OLD_PANEL" && test "$installed_drops" = "$old_drops" &&
    test ! -e "$drop" && test ! -L "$drop" || die isolated_previous_pin
  if (( ISOLATED_PANEL==1 )); then
    PANEL_EXEC="$identity"
    archive_lab || die lab_archive
  else
    OLD_MOTOR="$installed_path"
    MOTOR_EXEC="$identity"
  fi
else
  archive_lab || die lab_archive
  for unit in "$PANEL" "$MOTOR"; do
    test "$(systemctl is-active "$unit")" = active &&
    test "$(systemctl show -P User "$unit")" = "$OWNER" &&
    test "$(systemctl show -P Group "$unit")" = "$OWNER" &&
    test "$(systemctl show -P NeedDaemonReload "$unit")" = no &&
    test "$(systemctl show -P NoNewPrivileges "$unit")" = yes || die service_state
  done
  OLD_MOTOR="$(systemctl show -P WorkingDirectory "$MOTOR")"
  test "$OLD_MOTOR" = "$OLD_PANEL" || die old_motor_path
  root_pin "$OLD_MOTOR" "$OLD_MOTOR_SHA" "$OLD_PANEL_TREE" || die old_motor_pin
  test "$(systemctl show -P WorkingDirectory "$PANEL")" = "$OLD_PANEL" || die old_panel_path
  test "$(systemctl show -P DropInPaths "$MOTOR")" = "$MDIR/90-cia-d507-pinned.conf $MDIR/91-cia-d515-pinned.conf $MDIR/92-cia-d554-pinned.conf $MDIR/94-cia-d567-code-only.conf $MDIR/95-cia-d569-code-only.conf $MDIR/97-cia-d574-combined.conf $MDIR/98-cia-d581-combined.conf" || die motor_overrides
  test "$(systemctl show -P DropInPaths "$PANEL")" = "$PDIR/90-cia-d507-pinned.conf $PDIR/91-cia-d515-pinned.conf $PDIR/92-cia-d554-pinned.conf $PDIR/93-cia-d561-panel-only.conf $PDIR/94-cia-d567-code-only.conf $PDIR/95-cia-d569-code-only.conf $PDIR/97-cia-d574-combined.conf $PDIR/98-cia-d581-combined.conf" || die panel_overrides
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
  
fi

acquisition_idle() {
  local unit
  for unit in cia-collection-supervisor.service cia-post-collection.service cia-j1-n50-ws.service cia-j1-n50-ws-rotate.service; do
    test "$(systemctl show -P ActiveState "$unit")" = inactive || return 1
  done
}
if (( ISOLATED_PANEL==0 && ISOLATED_MOTOR==0 )); then
  acquisition_idle || die history_or_annual_active
fi
# Root-controlled new checkout. This is a GitHub download, never a market GET.
if [ ! -e "$ROOT" ] && [ ! -L "$ROOT" ]; then mkdir -m 0755 "$ROOT"; fi
root_directory "$ROOT" || die staging_root
if [ ! -e "$NEW" ] && [ ! -L "$NEW" ]; then
  STAGE="$(mktemp -d "$ROOT/.d583-stage-XXXXXXXX")"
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
assert type(s["current_session_open_positions"]) is int and 0<=s["current_session_open_positions"]<=50
if sys.argv[1]!="--preflight-only": assert s["current_session_open_positions"]==0
assert s["orders_sent"] is False and s["read_only"] is True
print("D583_OWNER_PREFLIGHT=PASS")
print("D583_OPEN_POSITIONS="+str(s["current_session_open_positions"]))
' "${1:-$MODE}"
}
# The UI intentionally exposes only the newest 50 OPEN intents. E04 proves
# the complete bounded inventory using the original owner-only AUTO2 reader;
# a hidden unfinished intent must never become invisible to the release gate.
owner_intent_inventory() {
  (cd "$NEW"; runuser -u "$OWNER" -- env PYTHONPATH="$NEW" PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 \
    "$PY" -B - "$PAPER" <<'INVENTORY_PY'
import hashlib,json,sys
from pathlib import Path
from crypto_intelligence_agent.paper_order_store import (
    SQLitePaperOrderJournal, _TABLES, _VERSION,
)
from crypto_intelligence_agent.paper_position_inspection import _read_database
from crypto_intelligence_agent.j4_private_paper_ws_operator_d425 import _private_directory
home=_private_directory(Path(sys.argv[1]))
def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":")).encode()).hexdigest()
with _read_database(home/"paper-orders.sqlite",_TABLES,"paper_order_meta",_VERSION) as db:
    rows=db.execute("SELECT intent_id,payload_sha256,snapshot_sha256 FROM paper_order_intents WHERE effect='OPEN' ORDER BY checkpoint_as_of_ms DESC,intent_id DESC LIMIT 4097").fetchall()
    if not 0<=len(rows)<=4096:
        raise ValueError("E04 bounded full OPEN inventory requires review")
    complete=[]
    visible=[]
    for row in rows:
        entry=SQLitePaperOrderJournal._checked_entry(db,row["intent_id"])
        if entry.snapshot.status.value not in ("FILLED","CANCELLED","REJECTED"):
            raise ValueError("E04 unfinished OPEN intent")
        events=[list(x) for x in db.execute(
            "SELECT sequence,payload_sha256 FROM paper_order_events WHERE intent_id=? ORDER BY sequence",
            (row["intent_id"],))]
        complete.append([row["intent_id"],row["payload_sha256"],row["snapshot_sha256"],events])
        if len(visible)<50:
            visible.append({"symbol":entry.intent.symbol,"side":entry.intent.position_side.value,
                            "status":entry.snapshot.status.value,"requested_units":str(entry.intent.requested_units),
                            "filled_units":str(entry.snapshot.filled_total_units),
                            "created_at_ms":entry.intent.created_at_ms})
    print(json.dumps({"count":len(rows),"digest":digest(complete),
                      "visible_digest":digest(visible)},sort_keys=True))
INVENTORY_PY
  )
}
# Type=simple is active before Python binds. Wait for real local readiness.
wait_panel_listener() {
  /usr/bin/timeout --signal=TERM --kill-after=5s 65s "$ROOT_PY" -I -B - <<'PANEL_READY_PY' || return 1
import errno,socket,time
deadline=time.monotonic()+60
while True:
    remaining=deadline-time.monotonic()
    if remaining<=0:
        raise SystemExit("D600_PANEL_LISTENER_TIMEOUT")
    try:
        with socket.create_connection(("127.0.0.1",8766),timeout=min(1,remaining)):
            break
    except OSError as exc:
        if not isinstance(exc,TimeoutError) and exc.errno not in (errno.ECONNREFUSED,errno.ETIMEDOUT):
            raise
    remaining=deadline-time.monotonic()
    if remaining>0:
        time.sleep(min(.5,remaining))
print("D600_PANEL_LISTENER_READY",flush=True)
PANEL_READY_PY
  test "$(systemctl is-active "$PANEL")" = active &&
    test "$(systemctl show -P WorkingDirectory "$PANEL")" = "$NEW"
}
panel_snapshot() {
  local inventory="" scope="${2:-combined}"
  if (( E04==1 )) && [ "$scope" != panel ]; then inventory="$(owner_intent_inventory)" || return 1; fi
  # The synchronous local panel is busy while it verifies journal/history
  # projections. D598 observed a healthy 200 after 10.65s; 8s was too short.
  # Keep every assertion and bound the ENTIRE HTTP snapshot independently.
  /usr/bin/timeout --signal=TERM --kill-after=5s 90s "$ROOT_PY" -I -B - "$1" "$inventory" "$scope" "$D604" <<'PY'
import hashlib,json,re,sys,time
from decimal import Decimal,localcontext
from urllib.request import build_opener,ProxyHandler
from urllib.error import HTTPError
o=build_opener(ProxyHandler({}))
deadline=time.monotonic()+85
isolated_panel=len(sys.argv)>3 and sys.argv[3]=="panel"
def get(path,codes=(200,)):
    remaining=deadline-time.monotonic()
    if remaining<=0:
        raise TimeoutError("D598 panel snapshot deadline")
    try:
        try:
            with o.open("http://127.0.0.1:8766"+path,timeout=min(35,remaining)) as r:
                code,raw=r.status,r.read(2_000_001)
        except HTTPError as e:
            code,raw=e.code,e.read(2_000_001)
        if code not in codes or not 1<=len(raw)<=2_000_000:
            raise ValueError("HTTP contract")
        if time.monotonic()>=deadline:
            raise TimeoutError("D598 panel snapshot deadline")
    except (OSError,ValueError) as exc:
        # No private response body, no new GET retry on invalid evidence.
        print("D598_PANEL_READBACK_FAILED stage="+sys.argv[1]+
              " endpoint="+path.split("?")[0]+" error="+type(exc).__name__,
              file=sys.stderr,flush=True)
        raise
    return code,raw
def load(path,codes=(200,)):
    code,raw=get(path,codes)
    return code,json.loads(raw)
t0=time.monotonic()
_,s=load("/api/paper-session")
session_seconds=time.monotonic()-t0
if len(sys.argv)>4 and sys.argv[4]=="1":
    print("D604_PANEL_HTTP_"+sys.argv[1].upper()+"_SECONDS="+format(session_seconds,".3f"),file=sys.stderr,flush=True)
_,p=load("/api/profile")
_,h=load("/api/paper-history?offset=0&limit=25")
_,jraw=get("/api/combination-research")
j=json.loads(jraw)
if not isolated_panel:
    _,a=load("/api/annual-research/1h")
assert s["status"]=="paper_journal_readback" and s["orders_sent"] is False
assert s["live_trading_authorized"] is False
assert all(type(s[k]) is int and s[k]>=0 for k in ("open_position_count","closed_position_count","position_count"))
assert s["position_count"]==s["open_position_count"]+s["closed_position_count"] and s["position_count"]>=1
assert s["open_position_count"]<=50
if not isolated_panel and sys.argv[1]!="staging": assert s["open_position_count"]==0
inventory=json.loads(sys.argv[2]) if len(sys.argv)>2 and sys.argv[2] else None
if isolated_panel:
    assert type(s["intent_count"]) is int and s["intent_count"]>=0
    assert len(s["intents"])==min(50,s["intent_count"])
    assert s["intents_more_available"] is (s["intent_count"]>50)
elif inventory is None:
    assert s["intents_more_available"] is False
    assert s["intent_count"]==len(s["intents"])
else:
    assert set(inventory)=={"count","digest","visible_digest"}
    assert type(inventory["count"]) is int and 0<=inventory["count"]<=4096
    assert all(re.fullmatch(r"[0-9a-f]{64}",inventory[k]) for k in ("digest","visible_digest"))
    assert type(s["intent_count"]) is int and s["intent_count"]==inventory["count"]
    assert len(s["intents"])==min(50,inventory["count"])
    assert s["intents_more_available"] is (inventory["count"]>50)
    assert hashlib.sha256(json.dumps(s["intents"],sort_keys=True,separators=(",",":")).encode()).hexdigest()==inventory["visible_digest"]
if not isolated_panel:
    assert all(x["status"] in ("FILLED","CANCELLED","REJECTED") for x in s["intents"])
assert h["orders_sent"] is False and h["position_count"]==s["position_count"]
assert p["orders_sent"] is False and p["applies_to"]=="future_paper_sessions_only"
assert re.fullmatch(r"[0-9a-f]{64}",p["revision"]) and not p["paper"].get("runner_trailing")
assert j["orders_sent"] is False and j["profile_modified"] is False
# A completed D572 job is replaceable only after verifying the exact
# persisted result and original matrix. Failed/running/unsaved jobs block.
if j["status"]!="idle":
    assert sys.argv[1]!="after" and j["status"]=="completed" and j.get("archive_status")=="saved"
    assert re.fullmatch(r"[0-9a-f]{32}",j["job_id"])
    _,saved_current=load("/api/combination-research/history/"+j["job_id"])
    assert saved_current["schema_version"]=="d572-lab-result-v1" and saved_current["status"]=="available"
    assert saved_current["orders_sent"] is saved_current["profile_modified"] is False
    assert saved_current["archive_origin"]=="persistent"
    assert re.fullmatch(r"[0-9a-f]{64}",saved_current["report_sha256"])
    assert saved_current["matrix_sha256"]==j["matrix_sha256"]
    assert saved_current["job"]=={k:v for k,v in j.items() if k!="archive_status"}
# All pages, bounded by the D572 catalogue; compare before/after with
# canonical identity, matrix and historical metadata, not list ordering.
history_rows={}
offset=0
total=None
for _ in range(11):
    _,history=load("/api/combination-research/history?offset="+str(offset))
    assert history["schema_version"]=="d572-lab-history-v1"
    assert history["orders_sent"] is history["profile_modified"] is False
    assert history["status"]=="available" and history["unavailable_on_page"]==0
    assert type(history["stored_count"]) is int and 1<=history["stored_count"]<=128
    assert history["capacity"]==128 and history["offset"]==offset
    if total is None: total=history["stored_count"]
    assert history["stored_count"]==total
    assert type(history["jobs"]) is list and len(history["jobs"])==min(12,total-offset)
    for row in history["jobs"]:
        key=row["job_id"]
        assert re.fullmatch(r"[0-9a-f]{32}",key) and key not in history_rows
        assert re.fullmatch(r"[0-9a-f]{64}",row["matrix_sha256"])
        history_rows[key]=row
    nxt=history["next_offset"]
    if len(history_rows)==total:
        assert nxt is None
        break
    assert type(nxt) is int and nxt==offset+12
    offset=nxt
assert len(history_rows)==total and "5227b48f94c54b47be2616e880e2b257" in history_rows
if j["status"]=="completed":
    assert j["job_id"] in history_rows
# Require a returned receipt from the actual D580 runtime (22:39:54 UTC).
# Staging is not release; retain flat, terminal intentions and J1 gates.
if not isolated_panel and sys.argv[1]!="staging":
    _,prior=load("/api/paper-decision-funnel")
    assert prior["schema_version"]=="d509-paper-decision-funnel-v1" and prior["orders_sent"] is False
    assert type(prior["last_lease_at_ms"]) is int and prior["last_lease_at_ms"]>=1796164794000
    assert prior["primary_result"]=="returned"
    assert type(prior["paper_event_counts"]["paper_risk_observation_ready"]) is int
    assert type(prior["paper_event_counts"]["paper_exit_lot_incompatible"]) is int
    assert type(prior["paper_event_counts"]["paper_expired_unarmed_open_cancelled"]) is int
annual=[]
if not isolated_panel:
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
    if not isolated_panel:
        _,f=load("/api/paper-decision-funnel")
        assert f["orders_sent"] is False and f["schema_version"]=="d509-paper-decision-funnel-v1"
        assert "cohort_join_server_lag_seen" in f["paper_event_counts"]
        assert "cohort_preparation_attempted" in f["paper_event_counts"]
        assert "paper_risk_conditional_loss_unavailable" in f["paper_event_counts"]
        assert "paper_risk_observation_ready" in f["paper_event_counts"]
        assert all(k in f["paper_event_counts"] for k in (
            "paper_other_open_pending_seen",
            "paper_health_denied_paper_local_route_unavailable",
            "paper_entry_fill_risk_denied",
            "paper_entry_fill_health_denied",
        ))
        assert all(k in f["paper_event_counts"] for k in (
            "paper_candidate_mark_retry_scheduled","paper_candidate_window_expired",
            "paper_candidate_quote_clock_wait_seen",
            "paper_exit_lot_incompatible","paper_expired_unarmed_open_cancelled",
        ))
        assert f["primary_failure_stage"]==f["primary_failure_category"]=="not_reported"
        assert "paper_quote_clock_abstentions" in f["counters"]
        # Until the new motor completes a lease, the previous receipt has no buffer metrics.
        assert "kline_receive_buffer_summary" in f
    _,saved=load("/api/combination-research/history/5227b48f94c54b47be2616e880e2b257")
    assert saved["schema_version"]=="d572-lab-result-v1" and saved["status"]=="available"
    assert saved["orders_sent"] is saved["profile_modified"] is False
    assert saved["archive_origin"]=="legacy_d569"
    assert saved["report_sha256"]=="065edce67b6890b7cab2e9874c9a697f7c33fe838a312951444bee82ac912f06"
    assert saved["matrix_sha256"]=="6161e2f9357724b2b8b0422f4154cb73ffba0b70755722fd7affbfa553fe4afd"
    assert saved["job"]["scenario_count"]==24 and saved["job"]["report"]["common_covered_symbol_hours"]==536
    _,html=get("/")
    assert all(x in html for x in (b'p-trailing-enabled',b'lab-add',b'matrix-resolution',b'exit-allocation-preview',b'annual-pairs',b'lab-history-refresh',b'lab-archive-matrix'))
    if inventory is not None or isolated_panel:
        assert all(x in html for x in (b'cost-scenario',b'cost-maker',b'cost-taker',
                                      b'cost-maintenance',b'cost-risk-result'))
        assert type(s["positions"]) is list and len(s["positions"])>0
        priced=0
        with localcontext() as ctx:
            ctx.prec=50
            for row in s["positions"]:
                pnl=row["conditional_result_before_funding_quote"]
                if pnl is None:
                    assert row.get("cost_breakdown") is None
                    continue
                c=row["cost_breakdown"]
                assert c["schema_version"]=="d584-frozen-paper-cost-breakdown-v1"
                assert c["orders_sent"] is c["funding_settlement_verified"] is False
                assert c["venue_fee_schedule_verified"] is c["unrealized_mark_pnl_available"] is False
                assert c["as_of_ms"]==row["as_of_ms"] and c["leverage_at_intent"]==row["leverage_at_intent"]
                assert Decimal(c["requested_margin_quote"])==Decimal(row["requested_margin_quote"])
                amounts={k:Decimal(c[k]) for k in ("gross_realized_quote","total_fee_quote",
                    "total_slippage_quote","total_cost_quote","net_before_funding_quote",
                    "remaining_entry_cost_quote","accumulated_before_funding_quote")}
                assert all(x.is_finite() for x in amounts.values())
                assert amounts["total_fee_quote"]>=0 and amounts["total_slippage_quote"]>=0
                assert amounts["total_cost_quote"]==amounts["total_fee_quote"]+amounts["total_slippage_quote"]
                assert amounts["gross_realized_quote"]-amounts["total_cost_quote"]==amounts["net_before_funding_quote"]==Decimal(pnl)
                assert amounts["net_before_funding_quote"]-amounts["remaining_entry_cost_quote"]==amounts["accumulated_before_funding_quote"]
                if row["status"]=="CLOSED":
                    assert amounts["remaining_entry_cost_quote"]==0
                priced+=1
        assert priced>0
# Digest used locally only. No private rows, policy or account details printed.
stable={"revision":p["revision"],"positions":s["position_count"],
        "open_positions":s["open_position_count"],"closed_positions":s["closed_position_count"],
        "intents":s["intents"],"scorecard":s["paper_scorecard"],"annual":annual,
        "research_catalogue":history_rows}
if isolated_panel:
    # The motor may make progress across the interface restart. Compare
    # immutable profile/catalogue, not mutable position counts or PnL.
    # Both snapshots independently validate all displayed financial rows.
    stable={"revision":p["revision"],"research_catalogue":history_rows}
elif inventory is not None:
    stable["full_open_intent_count"]=inventory["count"]
    stable["full_open_intent_digest"]=inventory["digest"]
print(hashlib.sha256(json.dumps(stable,sort_keys=True,separators=(",",":")).encode()).hexdigest())
PY
}
acquire_profile_lock() {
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
}
# The coprocess descriptors must stay owned by the calling shell. Both
# independent modes retain the same owner lock and release it via finish.
if (( ISOLATED_PANEL==1 )); then
  owner_preflight --preflight-only || die owner_readback
  acquire_profile_lock
  archive_lab || die final_lab_archive
  BEFORE="$(panel_snapshot before panel)" || die panel_initial_readback
  kill -0 "$LOCK_PID" || die profile_lock_lost
  PANEL_STOPPED=1
  systemctl stop "$PANEL"
  new_drop "$PDROP" panel || die panel_drop
  systemctl daemon-reload
  test "$(systemctl show -P WorkingDirectory "$PANEL")" = "$NEW" &&
    test "$(exec_identity "$PANEL")" = "$PANEL_EXEC" &&
    test "$(systemctl show -P MemoryMax "$PANEL")" = 201326592 || die panel_config
  systemctl start "$PANEL"
  wait_panel_listener || die isolated_panel_listener
  AFTER="$(panel_snapshot after panel)" || die isolated_panel_readback
  test "$BEFORE" = "$AFTER" && kill -0 "$LOCK_PID" &&
    test "$(systemctl is-active "$PANEL")" = active || die isolated_panel_readback
  RELEASED=1
  echo D599_PANEL_RELEASE=PASS
  echo D599_PANEL_COST_READBACK=PASS
  if (( D604==1 )); then echo D604_PANEL_CODE_ONLY_RELEASE=PASS; fi
  echo D599_ORDERS_SENT=NO
  exit 0
fi
if (( ISOLATED_MOTOR==1 )); then
  # No HTTP calls, panel availability, archive, annual report or history
  # acquisition gate. Changing the code pin does not restart the motor.
  paper_gate || die J1_gate
  acquire_profile_lock
  owner_preflight --confirm-paper-code-only || die owner_readback
  owner_intent_inventory >/dev/null || die full_open_intent_inventory
  MOTOR_PID="$(systemctl show -P MainPID "$MOTOR")"
  MOTOR_START="$(systemctl show -P ExecMainStartTimestampMonotonic "$MOTOR")"
  [[ "$MOTOR_PID" =~ ^[1-9][0-9]*$ && "$MOTOR_START" =~ ^[1-9][0-9]*$ ]] || die process_identity
  MOTOR_CWD="$(readlink -f "/proc/$MOTOR_PID/cwd")"
  test "$MOTOR_CWD" = "$OLD_MOTOR" &&
    root_pin "$MOTOR_CWD" "$OLD_MOTOR_SHA" "$OLD_PANEL_TREE" &&
    motor_same && kill -0 "$LOCK_PID" || die motor_runtime_pin
  # Keep all terminal/flat checks immediately adjacent to publication.
  owner_preflight --confirm-paper-code-only || die owner_readback
  owner_intent_inventory >/dev/null || die full_open_intent_inventory
  motor_same && kill -0 "$LOCK_PID" || die motor_transition
  new_drop "$MDROP" motor || die motor_drop
  systemctl daemon-reload
  test "$(systemctl show -P WorkingDirectory "$MOTOR")" = "$NEW" &&
    test "$(exec_identity "$MOTOR")" = "$MOTOR_EXEC" &&
    test "$(systemctl show -P Restart "$MOTOR")" = always &&
    test "$(systemctl show -P MemoryMax "$MOTOR")" = 671088640 || die motor_config
  kill -0 "$LOCK_PID" || die profile_lock_lost
  if motor_same; then
    echo D583_MOTOR=NEXT_NATURAL_LEASE
  else
    CURRENT_PID="$(systemctl show -P MainPID "$MOTOR")"
    [[ "$CURRENT_PID" =~ ^[1-9][0-9]*$ ]] &&
      test "$(systemctl is-active "$MOTOR")" = active &&
      test "$(readlink -f "/proc/$CURRENT_PID/cwd")" = "$NEW" || die motor_transition_uncertain
    echo D583_MOTOR=NATURAL_ROLLOVER_OBSERVED
  fi
  RELEASED=1
  echo D599_MOTOR_SELECTION=PASS
  if (( D615==1 )); then echo D615_MOTOR_CODE_ONLY_SELECTION=PASS; fi
  echo D583_MOTOR_NOT_RESTARTED_BY_INSTALLER=YES
  echo E04_FUNDING_CAPTURE_RUNTIME_NOT_YET_VERIFIED=YES
  echo D599_ORDERS_SENT=NO
  exit 0
fi
owner_preflight || die owner_readback
panel_snapshot staging >/dev/null || die panel_initial_readback
echo D583_STAGED_PREFLIGHT=PASS
echo "D583_PRODUCT_SHA=$PRODUCT_SHA"
if [ "$MODE" = --preflight-only ]; then
  echo D583_SERVICES_CHANGED=NO
  echo D583_PREFLIGHT_NOT_RELEASE=YES
  exit 0
fi

# No new backtest or profile save should be requested by the operator during
# this short release. Profile lock blocks saves, not new in-memory jobs.
paper_gate || die J1_gate
acquisition_idle || die history_or_annual_active
acquire_profile_lock
archive_lab || die final_lab_archive
BEFORE="$(panel_snapshot before)" || die final_readback
MOTOR_PID="$(systemctl show -P MainPID "$MOTOR")"
MOTOR_START="$(systemctl show -P ExecMainStartTimestampMonotonic "$MOTOR")"
[[ "$MOTOR_PID" =~ ^[1-9][0-9]*$ && "$MOTOR_START" =~ ^[1-9][0-9]*$ ]] || die process_identity
MOTOR_CWD="$(readlink -f "/proc/$MOTOR_PID/cwd")"
test "$MOTOR_CWD" = "$OLD_MOTOR" || die motor_runtime_path
root_pin "$MOTOR_CWD" "$OLD_MOTOR_SHA" "$OLD_PANEL_TREE" || die motor_runtime_pin
echo "D583_PRIOR_MOTOR_RUNTIME_SHA=$(git -C "$MOTOR_CWD" rev-parse HEAD)"
motor_same || die motor_transition
acquisition_idle || die history_or_annual_active
PANEL_STOPPED=1
systemctl stop "$PANEL"
new_drop "$PDROP" panel || die panel_drop
systemctl daemon-reload
test "$(systemctl show -P WorkingDirectory "$PANEL")" = "$NEW" &&
test "$(exec_identity "$PANEL")" = "$PANEL_EXEC" &&
test "$(systemctl show -P MemoryMax "$PANEL")" = 201326592 || die panel_config
systemctl start "$PANEL"
wait_panel_listener || die new_panel_listener
acquisition_idle || die history_or_annual_active
AFTER="$(panel_snapshot after)" || die new_panel_readback
test "$BEFORE" = "$AFTER" || die new_panel_readback
kill -0 "$LOCK_PID" && motor_same || die motor_transition_or_profile_lock
test "$(other_config)" = "$OTHER_CONFIG" && timers_ready || die other_units_changed
test "$(panel_snapshot after)" = "$BEFORE" || die final_paper_changed
acquisition_idle || die history_or_annual_active
echo D583_PANEL_READBACK=PASS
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
  echo D583_MOTOR=NEXT_NATURAL_LEASE
else
  CURRENT_PID="$(systemctl show -P MainPID "$MOTOR")"
  [[ "$CURRENT_PID" =~ ^[1-9][0-9]*$ ]] &&
    test "$(systemctl is-active "$MOTOR")" = active &&
    test "$(readlink -f "/proc/$CURRENT_PID/cwd")" = "$NEW" || die motor_transition_uncertain
  echo D583_MOTOR=NATURAL_ROLLOVER_OBSERVED
fi
RELEASED=1
echo "D583_OLD_MOTOR_PID=$MOTOR_PID"
echo "D583_OLD_MOTOR_START_MONOTONIC=$MOTOR_START"
echo D583_CODE_ONLY_RELEASE=PASS
echo D583_PROFILE_AND_LEDGER_NOT_REPLACED=YES
echo D583_BUFFERED_KLINE_RECEPTION_SELECTED=YES
if (( E04==1 )); then
  echo E04_CONSOLIDATED_D584_D585_D586_SELECTED=YES
  echo E04_NEW_PANEL_COST_READBACK=PASS
  echo E04_FULL_OPEN_INTENT_INVENTORY=PASS
  echo E04_FUNDING_CAPTURE_RUNTIME_NOT_YET_VERIFIED=YES
fi
echo D583_REAL_LAB_HISTORY_READBACK=PASS_24_SCENARIOS
echo D583_MOTOR_NOT_RESTARTED_BY_INSTALLER=YES
echo D583_ACQUISITION_AND_ANNUAL_UNCHANGED=YES
echo D583_ORDERS_SENT=NO
