"""Install or remove the explicitly authorised CIA broker access override.

Run as host root outside agente-financeiro-mcp-ops.service. This changes the
existing generic execution broker, so the additional access applies to every
client authorised to use its admin execution API, not only to CIA commands.
It neither starts a collector nor modifies PAPER data or trading configuration.
"""
from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path
import stat
import subprocess
import sys

UNIT = "agente-financeiro-mcp-ops.service"
ROOT_UID = 0
UNIT_FILE = Path("/etc/systemd/system") / UNIT
UNIT_SHA256 = "739d25376dec06c0d585cfc9fb892df9cdba504bd9ae3afc2ea02ad1f2a6ff9d"
DROP_DIR = Path("/etc/systemd/system") / (UNIT + ".d")
DROP = DROP_DIR / "90-cia-authorized-access.conf"
CONTENT = b"""# CIA authorised access; applies to ALL broker admin execution clients.
[Service]
CapabilityBoundingSet=CAP_DAC_OVERRIDE CAP_SETGID CAP_SETUID
ProtectHome=no
ReadWritePaths=/home/cia-probe
ReadWritePaths=/opt
ReadWritePaths=/etc/systemd/system
ReadWritePaths=/usr/local/sbin
"""


def run(*args: str) -> None:
    subprocess.run(args, check=True, timeout=60, stdin=subprocess.DEVNULL)


def preflight() -> None:
    if os.getuid() != 0 or os.geteuid() != 0:
        raise RuntimeError("host_root_required")
    status = Path("/proc/self/status").read_text()
    cap_line = next((line for line in status.splitlines() if line.startswith("CapEff:")), None)
    if cap_line is None:
        raise RuntimeError("host_capabilities_unavailable")
    effective = int(cap_line.split()[1], 16)
    required = (1 << 1) | (1 << 6) | (1 << 7)  # DAC_OVERRIDE, SETGID, SETUID
    if effective & required != required:
        raise RuntimeError("host_capabilities_unavailable")
    # A restart must not terminate the installer itself.
    if UNIT in Path("/proc/self/cgroup").read_text():
        raise RuntimeError("run_outside_broker_service")
    st = UNIT_FILE.lstat()
    if (not stat.S_ISREG(st.st_mode) or st.st_uid != ROOT_UID or st.st_nlink != 1
            or st.st_mode & 0o022 or UNIT_FILE.is_symlink()):
        raise RuntimeError("unit_file_unsafe")
    if hashlib.sha256(UNIT_FILE.read_bytes()).hexdigest() != UNIT_SHA256:
        raise RuntimeError("unit_file_changed_review_again")
    for path in (Path("/home/cia-probe"), Path("/opt"),
                 Path("/etc/systemd/system"), Path("/usr/local/sbin")):
        if not path.is_dir() or path.is_symlink():
            raise RuntimeError("required_directory_unavailable")


def existing_override() -> bool:
    if not DROP.exists() and not DROP.is_symlink():
        return False
    st = DROP.lstat()
    if (not stat.S_ISREG(st.st_mode) or st.st_uid != ROOT_UID or st.st_nlink != 1
            or st.st_mode & 0o022 or DROP.is_symlink() or DROP.read_bytes() != CONTENT):
        raise RuntimeError("override_changed_review_again")
    return True


def reload_and_restart() -> None:
    run("/usr/bin/systemctl", "daemon-reload")
    run("/usr/bin/systemd-analyze", "verify", str(UNIT_FILE))
    run("/usr/bin/systemctl", "restart", UNIT)
    run("/usr/bin/systemctl", "is-active", "--quiet", UNIT)


def install() -> str:
    preflight()
    DROP_DIR.mkdir(mode=0o755, exist_ok=True)
    st = DROP_DIR.lstat()
    if (not stat.S_ISDIR(st.st_mode) or st.st_uid != ROOT_UID or st.st_mode & 0o022
            or DROP_DIR.is_symlink()):
        raise RuntimeError("override_directory_unsafe")
    if existing_override():
        return "already_installed_no_restart"
    fd = os.open(DROP, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o644)
    with os.fdopen(fd, "wb") as out:
        out.write(CONTENT)
        out.flush()
        os.fsync(out.fileno())
    try:
        reload_and_restart()
    except Exception:
        # Only the exact file created above is eligible for rollback.
        if existing_override():
            DROP.unlink()
            run("/usr/bin/systemctl", "daemon-reload")
            run("/usr/bin/systemctl", "restart", UNIT)
        raise
    return "installed_service_active_readback_required"


def rollback() -> str:
    preflight()
    if not existing_override():
        return "already_absent_no_restart"
    DROP.unlink()
    reload_and_restart()
    return "override_removed_service_active"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("install", "rollback"))
    args = parser.parse_args()
    try:
        result = install() if args.action == "install" else rollback()
        print(result, flush=True)
        return 0
    except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
        print("access_change_failed:", type(exc).__name__, str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
