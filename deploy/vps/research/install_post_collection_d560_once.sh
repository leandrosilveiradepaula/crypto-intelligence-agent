#!/usr/bin/env bash
# D560: install only the offline post-collection timer; never touch D558/PAPER.
set -Eeuo pipefail
umask 077
die() { echo "D560_INSTALL_STOP=$1" >&2; exit 65; }
test "$#" = 4 && test "$1" = --confirm-offline-research-only || die scope
SHA="$2"; TREE="$3"; HOST="$4"
[[ "$SHA" =~ ^[0-9a-f]{40}$ && "$TREE" =~ ^[0-9a-f]{40}$ ]] || die pin
test "$(id -u)" = 0 && test "$(hostname)" = "$HOST" || die host
DEST=/opt/cia-post-collection
UNIT=/etc/systemd/system
SERVICE=cia-post-collection.service
TIMER=cia-post-collection.timer
LOCK=/run/cia-post-collection-install.lock
STAGE=
INSTALLED=0
COMMITTED=0
mkdir -m 0700 "$LOCK" || die installer_busy
cleanup() {
  rc=$?
  trap - EXIT
  if (( INSTALLED==1 && COMMITTED==0 )); then
    systemctl disable --now "$TIMER" >/dev/null 2>&1 || true
    rm -f -- "$UNIT/$SERVICE" "$UNIT/$TIMER"
    systemctl daemon-reload || true
    echo D560_INSTALL_ROLLED_BACK_CODE_RETAINED >&2
  fi
  if [ -n "$STAGE" ]; then rm -rf -- "$STAGE"; fi
  rmdir "$LOCK" || true
  exit "$rc"
}
trap cleanup EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM
idle() {
  test "$(systemctl show -P ActiveState cia-collection-supervisor.timer)" = active &&
  test -z "$(systemctl list-units --type=service --state=active,activating,deactivating \
    --no-legend --plain cia-collection-supervisor.service 'cia-j3-research@*.service' 'cia-j3-history-*.service')" ||
    return 1
}
idle || die acquisition_or_research_active
for path in /opt "$UNIT" /opt/cia-j3-research /opt/cia-j3-research/repo /opt/cia-j3-research/run.sh; do
  test -e "$path" && test ! -L "$path" && test "$(stat -c %u "$path")" = 0 || die unsafe_path
  mode="$(stat -c %a "$path")"
  (( (8#$mode & 022)==0 )) || die unsafe_mode
done
test "$(git -C /opt/cia-j3-research/repo rev-parse HEAD)" = 6c1b0b23cc5bfdd9874b9a13d8fa35a937407eec || die executor_pin
test "$(sha256sum /opt/cia-j3-research/run.sh | cut -d ' ' -f 1)" = 189e5ba522e4c08d00802eab1c597d20a97f843afe7e4c356fd171473bb84727 || die runner_pin
for path in "$DEST" "$UNIT/$SERVICE" "$UNIT/$TIMER"; do
  test ! -e "$path" && test ! -L "$path" || die existing_installation
done
export GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null GIT_TERMINAL_PROMPT=0
STAGE="$(mktemp -d /opt/.cia-d560-stage-XXXXXXXX)"
git init --quiet "$STAGE/repo"
git -C "$STAGE/repo" remote add origin https://github.com/leandrosilveiradepaula/crypto-intelligence-agent.git
git -C "$STAGE/repo" fetch --quiet --depth 1 --no-tags origin "$SHA"
git -C "$STAGE/repo" -c core.hooksPath=/dev/null checkout --quiet --detach FETCH_HEAD
test "$(git -C "$STAGE/repo" rev-parse HEAD)" = "$SHA" &&
  test "$(git -C "$STAGE/repo" rev-parse HEAD^{tree})" = "$TREE" || die source_pin
chmod -R a+rX,go-w "$STAGE/repo"
install -d -m 0755 "$DEST"
mv "$STAGE/repo" "$DEST/repo"
SRC="$DEST/repo/deploy/vps/research/post_collection"
idle || die state_changed
INSTALLED=1
install -m 0644 "$SRC/$SERVICE" "$UNIT/$SERVICE"
install -m 0644 "$SRC/$TIMER" "$UNIT/$TIMER"
systemd-analyze verify "$UNIT/$SERVICE" "$UNIT/$TIMER"
systemd-analyze calendar '*-*-* *:12:15 UTC' >/dev/null
systemctl daemon-reload
idle || die state_changed
systemctl enable --now "$TIMER"
test "$(systemctl show -P ActiveState "$TIMER")" = active &&
  test "$(systemctl show -P UnitFileState "$TIMER")" = enabled || die timer
# Activation marker last; any caught-up tick before this is inert.
install -m 0644 /dev/null "$DEST/activated"
COMMITTED=1
echo D560_OFFLINE_TIMER_INSTALL=PASS
echo "D560_REVIEWED_SHA=$SHA"
systemctl show "$TIMER" -p ActiveState,UnitFileState,NextElapseUSecRealtime
