#!/usr/bin/env bash
# D558 local supervisor installation: explicit reviewed baseline, no new GET.
set -Eeuo pipefail
umask 077
die() { printf 'D558_INSTALL_STOP=%s\n' "$1" >&2; exit 65; }
test "$#" = 10 && test "$1" = --confirm-reviewed-terminal || die explicit_scope_required
SHA="$2"; TREE="$3"; HOST="$4"; PLAN="$5"; PERMIT="$6"; TRADE="$7"; MARK="$8"; NOT_BEFORE="$9"; DEFER="${10}"
[[ "$SHA" =~ ^[0-9a-f]{40}$ && "$TREE" =~ ^[0-9a-f]{40}$ &&
   "$PLAN" =~ ^[0-9a-f]{64}$ && "$PERMIT" =~ ^[0-9a-f]{64}$ &&
   "$TRADE" =~ ^[0-9]+$ && "$MARK" =~ ^[0-9]+$ && "$NOT_BEFORE" =~ ^[0-9]+$ ]] ||
  die invalid_reviewed_identity
[[ "$DEFER" = none || "$DEFER" =~ ^agente-financeiro-admin-[0-9a-f]{32}\.service$ ]] || die invalid_defer_unit
test "$(id -u)" = 0 && test "$(hostname)" = "$HOST" || die wrong_host_or_admin
test "$(timedatectl show -p NTPSynchronized --value)" = yes || die clock_not_synchronized
OWNER=cia-probe
BASE=/home/cia-probe/agent
PY="$BASE/ws-venv/bin/python"
DEST=/opt/cia-collection-supervisor
STATE=/var/lib/cia-collection-supervisor
SERVICE=cia-collection-supervisor.service
TIMER=cia-collection-supervisor.timer
UNIT_DIR=/etc/systemd/system
REST=cia-j1-rest-hourly.service
ROT=cia-j1-n50-ws-rotate.service
WS=cia-j1-n50-ws.service
REST_DROP="$UNIT_DIR/$REST.d/93-cia-collection-supervisor.conf"
ROT_DROP="$UNIT_DIR/$ROT.d/93-cia-collection-supervisor.conf"
STAGE=
INSTALLED=0
COMMITTED=0
LOCK_DIR=/run/cia-collection-supervisor-install.lock
mkdir -m 0700 "$LOCK_DIR" || die installer_busy

cleanup() {
  local rc=$?
  trap - EXIT
  if (( INSTALLED==1 && COMMITTED!=1 )); then
    systemctl disable --now "$TIMER" >/dev/null 2>&1 || true
    systemctl stop "$SERVICE" >/dev/null 2>&1 || true
    rm -f -- "$UNIT_DIR/$SERVICE" "$UNIT_DIR/$TIMER" "$REST_DROP" "$ROT_DROP"
    systemctl daemon-reload || true
    echo D558_INSTALL_ROLLED_BACK_CODE_AND_STATE_RETAINED >&2
  fi
  if [ -n "$STAGE" ]; then rm -rf -- "$STAGE"; fi
  rmdir "$LOCK_DIR" || true
  exit "$rc"
}
trap cleanup EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM

idle() {
  local active status phase
  if [ "$DEFER" != none ]; then
    status="$(systemctl show -P ActiveState "$DEFER")" || return 1
    case "$status" in inactive|failed) ;; *) return 1;; esac
  fi
  active="$(systemctl list-units --type=service --state=active,activating,deactivating \
    --no-legend --plain 'cia-j3-research@*.service' 'cia-j3-history-*.service' \
    "$WS" "$REST" "$ROT" cia-j1-n50-managed.service)" || return 1
  test -z "$active" || return 1
  phase=$(( $(date -u +%s)%3600 ))
  (( phase>=1000 && phase<2850 )) || return 1
  test "$(systemctl show -P ActiveState cia-j1-n50-ws.timer)" = active &&
    test "$(systemctl show -P ActiveState cia-j1-n50-ws-rotate.timer)" = active &&
    test "$(systemctl show -P ActiveState cia-j1-rest-hourly.timer)" = inactive &&
    test "$(systemctl show -P Result "$WS")" = success &&
    test "$(systemctl show -P Result "$ROT")" = success
}
root_controlled() {
  local mode
  test -e "$1" && test ! -L "$1" && test "$(stat -c %u "$1")" = 0 || return 1
  mode="$(stat -c %a "$1")"
  (( (8#$mode & 022)==0 ))
}
idle || die active_recovery_collection_or_unhealthy_J1
for path in /opt "$UNIT_DIR" "$UNIT_DIR/$WS" "$UNIT_DIR/$REST" "$UNIT_DIR/$ROT"; do
  root_controlled "$path" || die unsafe_root_path
done
for path in "$DEST" "$STATE" "$UNIT_DIR/$SERVICE" "$UNIT_DIR/$TIMER" "$REST_DROP" "$ROT_DROP"; do
  test ! -e "$path" && test ! -L "$path" || die existing_installation_requires_review
done
for unit in "$REST" "$ROT"; do
  test "$(systemctl show -P User "$unit")" = "$OWNER" || die unexpected_J1_owner
  test -z "$(systemctl show -P DropInPaths "$unit")" || die unexpected_J1_overrides
done

export GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null GIT_TERMINAL_PROMPT=0
STAGE="$(mktemp -d /opt/.cia-d558-stage-XXXXXXXX)"
git init --quiet "$STAGE/repo"
git -C "$STAGE/repo" remote add origin https://github.com/leandrosilveiradepaula/crypto-intelligence-agent.git
git -C "$STAGE/repo" fetch --quiet --depth 1 --no-tags origin "$SHA"
git -C "$STAGE/repo" -c core.hooksPath=/dev/null checkout --quiet --detach FETCH_HEAD
test "$(git -C "$STAGE/repo" rev-parse HEAD)" = "$SHA" &&
  test "$(git -C "$STAGE/repo" rev-parse HEAD^{tree})" = "$TREE" || die source_pin
chmod -R a+rX,go-w "$STAGE/repo"
install -d -m 0755 "$DEST"
mv "$STAGE/repo" "$DEST/repo"
install -d -m 0700 -o "$OWNER" -g "$OWNER" "$STATE"
# Existing lock and actual disk coverage are checked by the owner, with zero GETs.
runuser -u "$OWNER" -- "$PY" -I -B "$DEST/repo/scripts/run_j3_local_supervisor_d558.py" initialize \
  --confirm-reviewed-terminal --plan-sha256 "$PLAN" --permit-sha256 "$PERMIT" \
  --trade-saved "$TRADE" --mark-saved "$MARK" --not-before-ms "$NOT_BEFORE"
idle || die state_changed_after_initialization
# No partial override: stage only two explicit REST guard drop-ins and one timer.
for dir in "$UNIT_DIR/$REST.d" "$UNIT_DIR/$ROT.d"; do
  if [ ! -e "$dir" ]; then install -d -m 0755 "$dir"; fi
  root_controlled "$dir" || die unsafe_override_directory
done
SRC="$DEST/repo/deploy/vps/research/local_supervisor"
INSTALLED=1
install -m 0644 "$SRC/$SERVICE" "$UNIT_DIR/$SERVICE"
install -m 0644 "$SRC/$TIMER" "$UNIT_DIR/$TIMER"
install -m 0644 "$SRC/rest-gate.conf" "$REST_DROP"
install -m 0644 "$SRC/rest-gate.conf" "$ROT_DROP"
systemd-analyze verify "$UNIT_DIR/$SERVICE" "$UNIT_DIR/$TIMER" "$UNIT_DIR/$REST" "$UNIT_DIR/$ROT"
systemd-analyze calendar '*-*-* *:18,36:15 UTC' >/dev/null
idle || die state_changed_before_activation
systemctl daemon-reload
test "$(systemctl show -P DropInPaths "$REST")" = "$REST_DROP" &&
  test "$(systemctl show -P DropInPaths "$ROT")" = "$ROT_DROP" || die guard_not_effective
systemctl enable --now "$TIMER"
test "$(systemctl show -P ActiveState "$TIMER")" = active &&
  test "$(systemctl show -P UnitFileState "$TIMER")" = enabled || die timer_not_active
# A persistent timer can catch up during activation; the marker keeps the
# worker inert until all checks have passed. After commit, never remove
# the REST guard as part of a failed installation rollback.
COMMITTED=1
install -m 0644 /dev/null "$DEST/activated"
echo D558_LOCAL_SUPERVISOR_INSTALL=PASS
echo D558_NO_MARKET_GET_DURING_INSTALL=YES
echo "D558_REVIEWED_CODE_SHA=$SHA"
systemctl show "$TIMER" -p ActiveState,UnitFileState,NextElapseUSecRealtime
