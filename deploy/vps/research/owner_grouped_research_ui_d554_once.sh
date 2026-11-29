#!/usr/bin/env bash
# D554: grouped, local administrative availability of the integrated D555 product.
# The research and PAPER phases have independent gates. Never repair J1 here.
# All product code is pinned; neither this script nor D551 downloads market data.
set -Eeuo pipefail
umask 077

PRODUCT_SHA="6c1b0b23cc5bfdd9874b9a13d8fa35a937407eec"
PRODUCT_TREE="9616cc2ca12deeeb0e43df5741b87ac5fdedba81"
RESEARCH_OLD_SHA="c227a797fa3a44e3762b84c996229fe8a8bcb3ab"
RESEARCH_INTERMEDIATE_SHA="cd30de2e1727f743e82712c72e4116c2ec396e66"
RUN_SHA="189e5ba522e4c08d00802eab1c597d20a97f843afe7e4c356fd171473bb84727"
UNIT_SHA="76184f338e6bcf6a9053ebab5740ff00a4680d0c0c68f454cff48342a947b2af"
PLAN_SHA="bb9a1bf5e8f69ad82f4d10f230245cdd9651d7c582ce9f6ea9a9b67256e84616"
OWNER="cia-probe"
BASE="/home/cia-probe/agent"
PY="$BASE/ws-venv/bin/python"
ROOT_PY="/usr/bin/python3"
HISTORY="$BASE/d528-history-20261124"
REPORTS="$BASE/d541-research-results"
POLICY="$BASE/d487-profile-20261123/strategy.json"
PAPER="$BASE/d487-profile-20261123/paper_live"
RESEARCH="/opt/cia-j3-research"
UNIT="/etc/systemd/system/cia-j3-research@.service"
RESEARCH_LOCK="$BASE/d539-history.lock"

die() { printf 'D554_DENIED=%s\n' "$1" >&2; exit 1; }
test "$(id -u)" = 0 || die root_shell_required
test "$#" -ge 2 && test "$#" -le 3 && test "$1" = "$PRODUCT_SHA" || die exact_reviewed_product_sha_required
MODE="$2"
case "$MODE" in preflight|research|paper|all) ;; *) die invalid_phase ;; esac
OWNER_APPROVED_PAPER_ONLY=0
if [ "$#" = 3 ]; then
  test "$MODE" = paper && test "$3" = --confirm-approved-paper-only ||
    die invalid_explicit_paper_authorization
  OWNER_APPROVED_PAPER_ONLY=1
fi
test -n "${CIA_D554_EXPECT_HOST:-}" &&
  test "$(hostname)" = "$CIA_D554_EXPECT_HOST" || die explicit_correct_host_pin_required
test -x "$PY" && test -x "$ROOT_PY" || die python_unavailable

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

root_controlled() {
  local mode
  test -e "$1" && test ! -L "$1" && test "$(stat -c %u "$1")" = 0 ||
    die research_path_not_root_controlled
  mode="$(stat -c %a "$1")"
  (( (8#$mode & 022) == 0 )) || die research_path_group_or_world_writable
}

research_identity() {
  local item
  for item in /opt "$RESEARCH" "$RESEARCH/repo" "$RESEARCH/repo/.git" "$RESEARCH/run.sh" "$UNIT"; do
    root_controlled "$item"
  done
  test "$(sha256sum "$RESEARCH/run.sh" | cut -d ' ' -f 1)" = "$RUN_SHA" ||
    die research_runner_changed
  test "$(sha256sum "$UNIT" | cut -d ' ' -f 1)" = "$UNIT_SHA" ||
    die research_unit_changed
  local current
  current="$(git -C "$RESEARCH/repo" rev-parse HEAD)"
  test -z "$(GIT_OPTIONAL_LOCKS=0 git -C "$RESEARCH/repo" status --porcelain --untracked-files=no)" ||
    die research_tracked_code_changed
  case "$current" in "$RESEARCH_OLD_SHA"|"$RESEARCH_INTERMEDIATE_SHA"|"$PRODUCT_SHA") ;;
    *) die unexpected_research_sha ;;
  esac
  if [ "$current" = "$PRODUCT_SHA" ]; then
    test "$(git -C "$RESEARCH/repo" rev-parse HEAD^{tree})" = "$PRODUCT_TREE" ||
      die research_tree_changed
  fi
  printf '%s\n' "$current"
}

research_idle() {
  local active
  active="$(systemctl list-units --type=service --state=active,activating,deactivating \
    --no-legend --plain 'cia-j3-research@*.service' 'cia-j3-history-*.service')"
  test -z "$active" || { printf 'D554_RESEARCH_BUSY\n' >&2; return 75; }
}

# Public source only. Never evaluate code from an owner-writable checkout as root.
export GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null GIT_TERMINAL_PROMPT=0
ROOT_STAGE="$(mktemp -d /var/tmp/cia-d554-product-XXXXXXXX)"
trap 'rm -rf -- "$ROOT_STAGE"' EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM
git init --quiet "$ROOT_STAGE/repo"
git -C "$ROOT_STAGE/repo" remote add origin \
  https://github.com/leandrosilveiradepaula/crypto-intelligence-agent.git
git -C "$ROOT_STAGE/repo" fetch --quiet --depth 1 --no-tags origin "$PRODUCT_SHA"
git -C "$ROOT_STAGE/repo" -c core.hooksPath=/dev/null checkout --quiet --detach FETCH_HEAD
test "$(git -C "$ROOT_STAGE/repo" rev-parse HEAD)" = "$PRODUCT_SHA" || die product_sha_mismatch
test "$(git -C "$ROOT_STAGE/repo" rev-parse HEAD^{tree})" = "$PRODUCT_TREE" || die product_tree_mismatch
chmod -R a+rX,go-w "$ROOT_STAGE/repo"
chmod 0755 "$ROOT_STAGE"
printf 'D554_PRODUCT_SHA=%s\n' "$PRODUCT_SHA"

owner_cmd() (
  cd "$ROOT_STAGE/repo"
  runuser -u "$OWNER" -- env PYTHONPATH="$ROOT_STAGE/repo" PYTHONDONTWRITEBYTECODE=1 "$PY" "$@"
)

inspect_permit() {
  owner_cmd -m scripts.manage_j3_acquisition_permit_d551 \
    --directory "$HISTORY" --expected-plan-sha256 "$PLAN_SHA"
}

research_preflight() (
  # The existing lock is required; the preflight must not create any new lock.
  test -f "$RESEARCH_LOCK" && test ! -L "$RESEARCH_LOCK" || die missing_research_lock
  test -f "$HISTORY/.d528-collect.lock" && test ! -L "$HISTORY/.d528-collect.lock" ||
    die missing_owner_lock
  test "$(stat -c %u "$RESEARCH_LOCK")" = "$(id -u "$OWNER")" &&
    test "$(stat -c %a "$RESEARCH_LOCK")" = 600 || die unsafe_research_lock
  exec 9<"$RESEARCH_LOCK"
  flock -n -x 9 || { echo D554_RESEARCH_BUSY; exit 75; }
  research_idle
  research_identity
  inspect_permit
)

research_apply() (
  research_preflight
  printf 'D554_RESEARCH_SCOPE=code_only;original_plan;permit_maximum_365_days_after_original_observation;no_market_GET;no_campaign_start\n'
  printf 'Para atualizar a pesquisa e autorizar o prazo historico finito, digite: AUTORIZO CONTINUIDADE HISTORICA\n'
  local approval current
  read -r -p 'Confirmacao: ' approval </dev/tty || die research_confirmation_required
  test "$approval" = "AUTORIZO CONTINUIDADE HISTORICA" || die research_not_authorized
  research_idle
  current="$(research_identity)"
  if [ "$current" != "$PRODUCT_SHA" ]; then
    bash "$ROOT_STAGE/repo/deploy/vps/research/upgrade_j3_executor_d551_once.sh" \
      "$current" "$PRODUCT_SHA" "$RUN_SHA" "$UNIT_SHA" "$RESEARCH_LOCK"
  fi
  test "$(research_identity)" = "$PRODUCT_SHA" || die research_upgrade_not_verified
  # D551 released the outer lock. Reacquire before issuing the owner-only permit.
  # If anything became active meanwhile, fail closed, preserving the installed code.
  exec 9<"$RESEARCH_LOCK"
  flock -n -x 9 || { echo D554_RESEARCH_BUSY_AFTER_CODE_UPGRADE; exit 75; }
  research_idle
  local permit fields present deadline result
  permit="$(inspect_permit)"
  fields="$("$ROOT_PY" -I -c '
import json,sys
d=json.load(sys.stdin)
assert d["status"]=="inspected" and d["plan_modified"] is False and d["public_gets"]==0
assert type(d["permit_present"]) is bool and type(d["maximum_deadline_ms"]) is int
print("yes" if d["permit_present"] else "no",d["maximum_deadline_ms"])
' <<<"$permit")"
  read -r present deadline <<<"$fields"
  if [ "$present" = no ]; then
    result="$(owner_cmd -m scripts.manage_j3_acquisition_permit_d551 \
      --directory "$HISTORY" --expected-plan-sha256 "$PLAN_SHA" \
      --issue --deadline-ms "$deadline" --confirm-annual-retrospective-continuity)"
    printf '%s\n' "$result"
  fi
  result="$(inspect_permit)"
  "$ROOT_PY" -I -c '
import json,sys
d=json.load(sys.stdin)
assert d["status"]=="inspected" and d["permit_present"] is True
assert d["acquisition_window_open"] is True and d["plan_modified"] is False
assert d["effective_deadline_ms"]>d["original_deadline_ms"] and d["public_gets"]==0
print(json.dumps(d,sort_keys=True,separators=(",",":")))
' <<<"$result"
  printf 'D554_RESEARCH=PASS\nD554_RESEARCH_CODE_SHA=%s\n' "$PRODUCT_SHA"
  printf 'D554_CAMPAIGN_STARTED=NO\n'
)

annual_preflight() {
  # Bound virtual memory conservatively below the existing 192 MiB panel limit.
  # A real report that does not fit is an explicit blocker, not a reason to raise it.
  owner_cmd -c '
import json,resource,sys
from pathlib import Path
resource.setrlimit(resource.RLIMIT_AS,(144*1024**2,144*1024**2))
from crypto_intelligence_agent.j5_annual_research_d552 import read_annual_results
home=Path(sys.argv[1])
a=read_annual_results(home,"1h")
assert a["scenario_count"]==240 and a["orders_sent"] is False and a["profile_modified"] is False
fine=home/"annual5m-d547.json"
if fine.exists() or fine.is_symlink():
    b=read_annual_results(home,"comparison")
    assert b["hourly_report_sha256"]==a["source_report_sha256"] and b["scenario_count"]==240
    assert b["paired_effect_estimated"] is False
    fine_sha=b["five_minute_report_sha256"]
else:
    fine_sha="absent"
print(json.dumps({"status":"annual_owner_readback_pass","scenario_count":240,
                  "hourly_sha":a["source_report_sha256"],"fine_sha":fine_sha,
                  "public_gets":0,"orders_sent":False},sort_keys=True))
' "$REPORTS"
}

paper_preflight() {
  local report pins
  owner_cmd -m scripts.preflight_paper_owner_d505 \
    --paper-directory "$PAPER" --policy-file "$POLICY" |
    "$ROOT_PY" -I -c '
import json,sys
d=json.load(sys.stdin)
assert d["status"]=="private_owner_paper_readback_consistent" and d["orders_sent"] is False
assert d["current_session_open_positions"]==0
print("D554_PAPER_OWNER_READBACK=PASS_ZERO_OPEN")
'
  report="$(annual_preflight)"
  pins="$("$ROOT_PY" -I -c '
import json,re,sys
d=json.load(sys.stdin)
assert d["status"]=="annual_owner_readback_pass" and d["scenario_count"]==240
assert d["public_gets"]==0 and d["orders_sent"] is False
assert re.fullmatch("[0-9a-f]{64}",d["hourly_sha"])
assert d["fine_sha"]=="absent" or re.fullmatch("[0-9a-f]{64}",d["fine_sha"])
print(d["hourly_sha"],d["fine_sha"])
' <<<"$report")"
  read -r D554_HOURLY_SHA D554_FINE_SHA <<<"$pins"
  export D554_HOURLY_SHA D554_FINE_SHA
  printf '%s\n' "$report"
}

# Preserve the established D525 cutover transaction and local PAPER gate.
paper_cutover() (
set -Eeuo pipefail
umask 077

APPROVED_SHA="${1:-}"
EXPECTED_HOST="${CIA_D554_EXPECT_HOST:-}"
OLD_SHA="4c3b123785318249c20b343ceb721dbf1a431f73"
PRODUCT_SHA="6c1b0b23cc5bfdd9874b9a13d8fa35a937407eec"
PRODUCT_TREE="9616cc2ca12deeeb0e43df5741b87ac5fdedba81"
OWNER="cia-probe"
BASE="/home/cia-probe/agent"
PY="$BASE/ws-venv/bin/python"
ROOT_PY="/usr/bin/python3"
PAPER="$BASE/d487-profile-20261123/paper_live"
POLICY="$BASE/d487-profile-20261123/strategy.json"
REPORTS="$BASE/d541-research-results"
PANEL_ARGV="$PY -m scripts.serve_paper_profile_lab_d487 --enable-owner-paper-profile --policy-file $POLICY --historical-directory $BASE/d495-resident-20261123/j2 --paper-session-directory $PAPER --demo-position-directory $BASE/d482-demo-20261123/paper"
PANEL_MEMORY_MAX=201326592
MOTOR="cia-paper-research-d498.service"
PANEL="cia-paper-config-d498.service"
J1="cia-j1-n50-ws.timer"
MOTOR_BASE="/etc/systemd/system/$MOTOR.d/90-cia-d507-pinned.conf"
PANEL_BASE="/etc/systemd/system/$PANEL.d/90-cia-d507-pinned.conf"
MOTOR_OLD="/etc/systemd/system/$MOTOR.d/91-cia-d515-pinned.conf"
PANEL_OLD="/etc/systemd/system/$PANEL.d/91-cia-d515-pinned.conf"
MOTOR_DROP="/etc/systemd/system/$MOTOR.d/92-cia-d554-pinned.conf"
PANEL_DROP="/etc/systemd/system/$PANEL.d/92-cia-d554-pinned.conf"
RUN_LOCK="/run/cia-paper-d519-cutover.lock" # shared cutover lock
LOCK_CREATED=0
ROLLBACK_ARMED=0
LOCK_IN=""
LOCK_PID=""
OLD_CODE=""

die() { printf 'D554_DENIED=%s\n' "$1" >&2; exit 1; }

finish() {
  local rc="$?"
  trap - EXIT
  if [ "$ROLLBACK_ARMED" = "1" ]; then
    printf 'D554_ROLLBACK=START rc=%s\n' "$rc" >&2
    systemctl stop "$MOTOR" "$PANEL" || true
    rm -f -- "$MOTOR_DROP" "$PANEL_DROP" || true
    systemctl daemon-reload || true
    if [ "$(systemctl show -P WorkingDirectory "$MOTOR")" = "$OLD_CODE" ] &&
       [ "$(systemctl show -P WorkingDirectory "$PANEL")" = "$OLD_CODE" ]; then
      systemctl start "$PANEL" || true
      systemctl start "$MOTOR" || true
      systemctl is-active "$MOTOR" "$PANEL" "$J1" || true
      printf 'D554_ROLLBACK=ATTEMPTED_VERIFY_UNITS\n' >&2
    else
      printf 'D554_ROLLBACK=MANUAL_REQUIRED_OLD_PATH_NOT_EFFECTIVE\n' >&2
    fi
  fi
  if [ -n "$LOCK_IN" ]; then
    exec {LOCK_IN}>&- || true
  fi
  if [ "$LOCK_CREATED" = "1" ]; then
    rmdir "$RUN_LOCK" || true
  fi
  exit "$rc"
}
trap finish EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM

test "$(id -u)" = "0" || die "root_shell_required"
test "$#" = "1" && [[ "$APPROVED_SHA" =~ ^[0-9a-f]{40}$ ]] ||
  die "exact_reviewed_product_sha_required"
test "$APPROVED_SHA" = "$PRODUCT_SHA" || die "unapproved_product_revision"
test -n "$EXPECTED_HOST" && test "$(hostname)" = "$EXPECTED_HOST" ||
  die "explicit_correct_host_pin_required"
test -d "$BASE" && test ! -L "$BASE" || die "owner_home_unsafe"
test -x "$PY" && test -x "$ROOT_PY" || die "python_unavailable"
mkdir -m 0700 "$RUN_LOCK" || die "another_cutover_or_stale_lock"
LOCK_CREATED=1
for unit in "$MOTOR" "$PANEL"; do
  test "$(systemctl show -P User "$unit")" = "$OWNER" || die "service_owner_changed"
  test "$(systemctl is-active "$unit")" = "active" || die "paper_service_inactive"
done
paper_gate || die "J1_gate_not_ready"
case "$(systemctl show -P ExecStart "$PANEL")" in
  *"argv[]=$PANEL_ARGV ;"*) ;;
  *) die "unexpected_panel_execstart" ;;
esac
test "$(systemctl show -P MemoryMax "$PANEL")" = "$PANEL_MEMORY_MAX" ||
  die "panel_memory_limit_changed"
OLD_CODE="$(systemctl show -P WorkingDirectory "$MOTOR")"
case "$OLD_CODE" in
  "$BASE"/d515-paper-cutover-????????/repo) ;;
  *) die "unexpected_D515_code_path" ;;
esac
test "$(systemctl show -P WorkingDirectory "$PANEL")" = "$OLD_CODE" ||
  die "different_paper_code_paths"
test "$(systemctl show -P DropInPaths "$MOTOR")" = "$MOTOR_BASE $MOTOR_OLD" ||
  die "motor_overrides_changed"
test "$(systemctl show -P DropInPaths "$PANEL")" = "$PANEL_BASE $PANEL_OLD" ||
  die "panel_overrides_changed"
for file in "$MOTOR_BASE" "$PANEL_BASE"; do
  test -f "$file" && test ! -L "$file" || die "base_override_unsafe"
done
for file in "$MOTOR_OLD" "$PANEL_OLD"; do
  test -f "$file" && test ! -L "$file" || die "old_override_unsafe"
  cmp -s "$file" <(printf '[Service]\nWorkingDirectory=%s\n' "$OLD_CODE") ||
    die "old_override_content_changed"
done
for file in "$MOTOR_DROP" "$PANEL_DROP"; do
  test ! -e "$file" && test ! -L "$file" || die "new_override_already_exists"
done
test "$(runuser -u "$OWNER" -- git -C "$OLD_CODE" rev-parse HEAD)" = "$OLD_SHA" ||
  die "installed_sha_changed"
test -z "$(runuser -u "$OWNER" -- git -C "$OLD_CODE" status --porcelain --untracked-files=no)" ||
  die "installed_tracked_code_changed"

# Root uses only system Python for sanitized HTTP checks. Product code runs as owner.
check_zero_open() {
  curl --noproxy '*' --fail --silent --show-error --max-time 8 \
    "http://127.0.0.1:8766/api/paper-session" |
    "$ROOT_PY" -I -c '
import json, sys
s = json.load(sys.stdin)
if not (s.get("status") == "paper_journal_readback"
        and s.get("orders_sent") is False
        and type(s.get("open_position_count")) is int
        and s["open_position_count"] == 0
        and type(s.get("position_count")) is int
        and s["position_count"] >= 1
        and s.get("closed_position_count") == s["position_count"]):
    sys.exit("D554_DENIED=nonzero_open_or_invalid_session")
print("D554_PAPER_OPEN=0")
'
}
check_zero_open

STAGE="$(mktemp -d "$BASE/d554-paper-cutover-XXXXXXXX")"
chown "$OWNER:$OWNER" "$STAGE"
chmod 0700 "$STAGE"
REPO="$STAGE/repo"
runuser -u "$OWNER" -- git init --quiet "$REPO"
runuser -u "$OWNER" -- git -C "$REPO" remote add origin \
  "https://github.com/leandrosilveiradepaula/crypto-intelligence-agent.git"
runuser -u "$OWNER" -- env GIT_TERMINAL_PROMPT=0 \
  git -C "$REPO" fetch --quiet --depth 1 --no-tags origin "$APPROVED_SHA"
runuser -u "$OWNER" -- git -C "$REPO" checkout --quiet --detach FETCH_HEAD
test "$(runuser -u "$OWNER" -- git -C "$REPO" rev-parse HEAD)" = "$PRODUCT_SHA" ||
  die "unapproved_product_revision"
test "$(runuser -u "$OWNER" -- git -C "$REPO" rev-parse HEAD^{tree})" = "$PRODUCT_TREE" ||
  die "product_tree_mismatch"
test -z "$(runuser -u "$OWNER" -- git -C "$REPO" status --porcelain)" ||
  die "staged_code_not_clean"
test -f "$REPO/crypto_intelligence_agent/j2_configurable_indicators_d513.py" ||
  die "indicator_delivery_missing"
test -f "$REPO/crypto_intelligence_agent/j3_archived_strategy_comparison_d512.py" ||
  die "comparison_delivery_missing"
test -f "$REPO/crypto_intelligence_agent/j5_annual_research_d552.py" ||
  die "annual_projection_missing"
test -f "$REPO/web/app/annual-results.js" || die "annual_ui_missing"
for module in j3_retrospective_warmup_d516 j3_observed_exit_scenarios_d517 j3_intrahour_replay_d518 j3_combination_research_d520 j3_local_research_job_d522; do
  test -f "$REPO/crypto_intelligence_agent/$module.py" || die "research_delivery_missing"
done
printf 'D554_CODE_PIN=%s\n' "$APPROVED_SHA"

owner_preflight() {
  runuser -u "$OWNER" -- env PYTHONPATH="$REPO" PYTHONDONTWRITEBYTECODE=1 \
    "$PY" -m scripts.preflight_paper_owner_d505 \
      --paper-directory "$PAPER" --policy-file "$POLICY"
}

# The owner has already supplied a real D524 RESEARCH PASS (90 scenarios).
# Do not recompute D521/D524 during a production cutover. Validate compatibility
# with the actual private journal/profile, and verify the new API contract below.
owner_preflight
check_zero_open
paper_gate || die "J1_gate_not_ready_after_preflight"
printf 'D554_PREFLIGHT=PASS_NO_SERVICE_CHANGED\n'
printf 'D554_SCOPE=only_two_paper_services;annual_readonly_optin;old_overrides_preserved;J1_untouched;no_orders\n'
printf 'Nao altere o perfil enquanto a atualizacao estiver em andamento.\n'
printf 'Para publicar o codigo PAPER acima, digite: AUTORIZO CUTOVER PAPER\n'
APPROVAL=""
if [ "$OWNER_APPROVED_PAPER_ONLY" = 1 ]; then
  # Explicit root-operator request after recorded PO approval, exact product pin.
  # This is PAPER-only; not an implicit grant from successful CI or a fake TTY.
  printf 'D554_PAPER_APPROVAL_SOURCE=EXPLICIT_ADMIN_JOB\n'
else
  if ! read -r -p 'Confirmacao: ' APPROVAL < /dev/tty; then
    printf 'D554_RELEASE=NOT_AUTHORIZED_NO_TTY\n'
    exit 75
  fi
  if [ "$APPROVAL" != "AUTORIZO CUTOVER PAPER" ]; then
    printf 'D554_RELEASE=NOT_AUTHORIZED\n'
    exit 75
  fi
fi
printf 'D554_RELEASE_AUTHORIZED=YES\n'

# Use the existing owner profile lock, preventing API profile saves while
# either revision is being switched/rolled back. No policy bytes are changed.
coproc PROFILE_LOCK {
  runuser -u "$OWNER" -- env PYTHONPATH="$REPO" PYTHONDONTWRITEBYTECODE=1 \
    "$PY" -u -c '
import sys
from pathlib import Path
from crypto_intelligence_agent.paper_profile_d487 import _owner_lock, _private_directory
with _owner_lock(_private_directory(Path(sys.argv[1]).parent)):
    print("LOCKED", flush=True)
    sys.stdin.buffer.read(1)
' "$POLICY"
}
LOCK_PID="$PROFILE_LOCK_PID"
LOCK_IN="${PROFILE_LOCK[1]}"
LOCK_OUT="${PROFILE_LOCK[0]}"
read -r -t 10 -u "$LOCK_OUT" lock_status || die "profile_lock_unavailable"
test "$lock_status" = "LOCKED" && kill -0 "$LOCK_PID" ||
  die "profile_lock_not_held"

check_zero_open
paper_gate || die "J1_gate_not_ready_at_cutover"
ROLLBACK_ARMED=1
systemctl stop "$MOTOR"
check_zero_open
systemctl stop "$PANEL"

# Add a later drop-in, preserving both D507 and D515 overrides and old checkouts.
( set -o noclobber; printf '[Service]\nWorkingDirectory=%s\n' "$REPO" > "$MOTOR_DROP" )
( set -o noclobber
  printf '[Service]\nWorkingDirectory=%s\nExecStart=\nExecStart=%s --annual-report-directory %s\n' \
    "$REPO" "$PANEL_ARGV" "$REPORTS" > "$PANEL_DROP"
)
chmod 0644 "$MOTOR_DROP" "$PANEL_DROP"
systemctl daemon-reload
for unit in "$MOTOR" "$PANEL"; do
  test "$(systemctl show -P WorkingDirectory "$unit")" = "$REPO" ||
    die "new_override_not_effective"
done
case "$(systemctl show -P ExecStart "$PANEL")" in
  *"argv[]=$PANEL_ARGV --annual-report-directory $REPORTS ;"*) ;;
  *) die "annual_optin_not_effective" ;;
esac
test "$(systemctl show -P MemoryMax "$PANEL")" = "$PANEL_MEMORY_MAX" ||
  die "panel_memory_limit_changed"
kill -0 "$LOCK_PID" || die "profile_lock_lost"
systemctl start "$PANEL"

# Verify deployed product before allowing the new motor to start.
# A legitimately absent completed lease is not a broken route.
READY=0
for attempt in $(seq 1 15); do
  if "$ROOT_PY" -I - <<'PY'
import json, os
from urllib.request import build_opener, ProxyHandler
from urllib.error import HTTPError
o = build_opener(ProxyHandler({}))
def get(path):
    try:
        with o.open("http://127.0.0.1:8766" + path, timeout=4) as r:
            return r.status, r.read(2_000_001)
    except HTTPError as e:
        return e.code, e.read(2_000_001)
def load(path, status):
    code, data = get(path)
    if code not in status or len(data) > 2_000_000:
        raise RuntimeError("endpoint")
    return code, json.loads(data)
def require(ok):
    if not ok:
        raise RuntimeError("contract")
try:
    _, session = load("/api/paper-session", (200,))
    require(session.get("orders_sent") is False
            and session.get("open_position_count") == 0
            and session["paper_scorecard"]["schema_version"] ==
                "d511-observed-paper-closed-scorecard-v1")
    _, page = load("/api/paper-history?offset=0&limit=25", (200,))
    require(page.get("orders_sent") is False
            and page.get("position_count") == session["position_count"])
    _, profile = load("/api/profile", (200,))
    require(profile.get("orders_sent") is False
            and profile.get("applies_to") == "future_paper_sessions_only")
    code, funnel = load("/api/paper-decision-funnel", (200,503))
    require(funnel.get("orders_sent") is False and
            (funnel.get("schema_version") == "d509-paper-decision-funnel-v1"
             if code == 200 else funnel.get("status") == "no_valid_completed_public_lease"))
    _, comparison = load("/api/strategy-comparison", (400,))
    require(comparison.get("status") == "invalid_comparison_periods"
            and comparison.get("orders_sent") is False)
    _, job = load("/api/combination-research", (200,))
    require(job.get("schema_version") == "d522-owner-local-research-job-v1"
            and job.get("status") == "idle"
            and job.get("orders_sent") is False and job.get("profile_modified") is False)
    code, html = get("/")
    require(code == 200 and b"ci-sma-0-enabled" in html
            and b"ci-pivot-enabled" in html and b"compare-history" in html
            and b"compare-retro" in html and b"compare-resolution" in html
            and b"compare-horizon" in html and b"ci-rsi-enabled" in html
            and b"matrix-start" in html and b"matrix-grid-enabled" in html
            and b"rsi_filter" in html and b"annual-refresh" in html
            and b"annual-overview" in html)
    code, js = get("/annual-results.js")
    require(code == 200 and b"comparisonCard" in js)
    _, annual = load("/api/annual-research/1h", (200,))
    require(annual.get("schema_version") == "d552-annual-results-v1"
            and annual.get("status") == "annual_report_available"
            and annual.get("resolution") == "1h"
            and annual.get("source_report_sha256") == os.environ["D554_HOURLY_SHA"]
            and annual.get("scenario_count") == 240 and len(annual["rows"]) == 240
            and len(annual["sign_counts_by_horizon"]) == 5
            and sum(annual["sign_counts"].values()) == 240
            and annual.get("orders_sent") is False
            and annual.get("profile_modified") is False
            and annual.get("out_of_sample_results_validated") is False)
    for h in ("48", "168", "720", "1440", "2160"):
        require(sum(annual["sign_counts_by_horizon"][h].values()) == 48)
    expected_fine = os.environ["D554_FINE_SHA"]
    if expected_fine == "absent":
        for path in ("/api/annual-research/5m", "/api/annual-research/comparison"):
            _, result = load(path, (503,))
            require(result.get("status") == "annual_report_unavailable"
                    and result.get("orders_sent") is False)
    else:
        _, fine = load("/api/annual-research/5m", (200,))
        require(fine.get("source_report_sha256") == expected_fine
                and fine.get("scenario_count") == 240
                and fine.get("orders_sent") is False)
        _, pair = load("/api/annual-research/comparison", (200,))
        require(pair.get("schema_version") == "d553-annual-comparison-view-v1"
                and pair.get("hourly_report_sha256") == os.environ["D554_HOURLY_SHA"]
                and pair.get("five_minute_report_sha256") == expected_fine
                and pair.get("scenario_count") == 240
                and pair.get("paired_effect_estimated") is False
                and pair.get("path_membership_independently_verified") is False
                and pair.get("orders_sent") is False)
except (OSError, ValueError, KeyError, TypeError, RuntimeError):
    raise SystemExit(1)
print("D554_ANNUAL_REPORT_ENDPOINT=PASS_240_SCENARIOS")
print("D554_PANEL_ENDPOINTS=PASS")
PY
  then
    READY=1
    break
  fi
  sleep 1
done
test "$READY" = "1" || die "new_panel_contract_not_ready"

# Prove the real POST route and same-origin guard without triggering a new
# backtest while the motor is stopped. No valid research request is submitted.
"$ROOT_PY" -I - <<'PY'
import json
from urllib.request import build_opener, ProxyHandler, Request
from urllib.error import HTTPError
o = build_opener(ProxyHandler({}))
base = "http://127.0.0.1:8766"
url = base + "/api/combination-research"
def check_rejected(headers, expected_code, expected_status):
    request = Request(url, data=b'{"horizon_hours":0}', headers=headers, method="POST")
    try:
        with o.open(request, timeout=5):
            raise RuntimeError("invalid request accepted")
    except HTTPError as e:
        raw = e.read(4097)
        assert e.code == expected_code and len(raw) <= 4096
        assert json.loads(raw)["status"] == expected_status
check_rejected({"Content-Type":"application/json"}, 403, "same_origin_json_required")
check_rejected({"Content-Type":"application/json","Origin":base,
                "X-CIA-Paper-Profile":"1"}, 400, "research_request_rejected")
with o.open(url, timeout=5) as response:
    raw = response.read(4097)
    assert response.status == 200 and len(raw) <= 4096
job = json.loads(raw)
assert job["schema_version"] == "d522-owner-local-research-job-v1"
assert job["status"] == "idle"
assert job["orders_sent"] is False and job["profile_modified"] is False
print("D554_RESEARCH_ENDPOINT_GUARDS=PASS")
PY

owner_preflight
paper_gate || die "J1_gate_not_ready_before_motor"
kill -0 "$LOCK_PID" || die "profile_lock_lost"
systemctl start "$MOTOR"
test "$(systemctl is-active "$MOTOR")" = "active" || die "new_motor_inactive"
test "$(systemctl is-active "$PANEL")" = "active" || die "new_panel_inactive"
paper_gate || die "J1_gate_not_ready_after_cutover"
ROLLBACK_ARMED=0
printf 'D554_RELEASE=PASS\n'
printf 'D554_CODE_SHA=%s\n' "$APPROVED_SHA"
printf 'D554_J1_UNTOUCHED=YES\n'
printf 'D554_LIVE_ORDERS=NO\n'
printf 'D554_OLD_CODE_AND_OVERRIDES_PRESERVED=YES\n'
printf 'D554_PROFILE_AND_LEDGER_NOT_REPLACED=YES\n'
printf 'D554_NO_REPEATED_BACKTEST_DURING_CUTOVER=YES\n'
printf 'D554_ANNUAL_1H_REAL_REPORT_READ=YES\n'
printf 'D554_FUNDING_LIQUIDATION_OOS_NOT_VALIDATED=YES\n'

)

case "$MODE" in
  preflight)
    research_preflight
    paper_preflight
    if paper_gate; then
      echo D554_PAPER_GATE=READY_FOR_LOCAL_CONFIRMATION
    else
      echo D554_PAPER_GATE=DEFERRED_J1_NOT_READY
    fi
    echo D554_PREFLIGHT_ONLY=YES
    ;;
  research)
    research_apply
    ;;
  paper)
    paper_preflight
    paper_gate || { echo D554_PAPER_DEFERRED_J1_NOT_READY; exit 75; }
    paper_cutover "$PRODUCT_SHA"
    ;;
  all)
    research_apply
    paper_preflight
    paper_gate || { echo D554_PAPER_DEFERRED_J1_NOT_READY; exit 75; }
    paper_cutover "$PRODUCT_SHA"
    ;;
esac
