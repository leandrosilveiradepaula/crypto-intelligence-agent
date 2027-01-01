"""J1/D321: bounded owner N50 WS epoch refresh, independently scheduled.

One 36h-eligible attempt per prior cohort, no immediate/periodic provider
retry after 10006. The old epoch remains active until a COMPLETE new
D287/D314/D316 candidate is atomically committed. No service or orders.
"""
from __future__ import annotations

from contextlib import contextmanager
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import stat
import time
from typing import Any, Callable, Iterator

from crypto_intelligence_agent.bybit_ws_owner_lock import _safe_stat
from crypto_intelligence_agent.j1_n50_ws_epoch_rotation import (
    FILE_NAME,LOCK_NAME,MIN_ROTATION_AGE_MS,
    _OWNER_ROOT,_owner_path,_read_bytes,activate_n50_ws_epoch_once,
)
from crypto_intelligence_agent.j1_n50_ws_metadata_bootstrap import (
    cache_current_n50_ws_metadata_once,
)
from crypto_intelligence_agent.market_data import DataValidationError
from scripts.run_j1_current_ranked_epoch_once import (
    capture_and_seal_current_rank_once,
)
from scripts.run_j1_auto_closed24h_rank_once import RECOVERY_LATEST_START_MS

_ATTEMPT_PREFIX="rotation-attempt-"
_RECOVERY_PREFIX="rotation-reviewed-recovery-"
_SUCCESSOR_PREFIX="rotation-reviewed-successor-"
_HOUR_MS=3_600_000
_SHA=re.compile(r"[0-9a-f]{64}\Z")
_NAME=re.compile(r"j1-n50-ws-(?:manifest|private)-[0-9]{13}\Z")


def _report(status:str)->dict[str,Any]:
    return {
        "schema_version":"j1-n50-ws-owner-rotation-once-v1",
        "status":status,"rotation_due":False,
        "attempt_claimed":False,
        "rank_network_requests":0,
        "rank_closed_hour_end_ms":None,
        "rank_candidate_pool_count":None,
        "rank_complete_positive_24h_candidates":None,
        "rank_incomplete_24h_candidates":None,
        "rank_complete_zero_turnover_candidates":None,
        "rank_all_candidate_windows_complete24h":False,
        "rank_catalog_census_matches_before_after":False,
        "rank_candidate_pool_digest_sha256":None,
        "rank_digest_sha256":None,
        "metadata_network_requests":0,
        "new_epoch_activated":False,
        "ranked_scope_sha256":None,
        "ws_metadata_sha256":None,
        "old_epoch_preserved":True,
        "rest_database_modified":False,"systemd_modified":False,
        "orders_sent":False,"live_trading_authorized":False,
        "marketwide_top50_verified":False,
    }


@contextmanager
def _lock_rotation(state_directory:Path)->Iterator[None]:
    from fcntl import LOCK_EX,LOCK_NB,LOCK_UN,flock
    file=state_directory/".rotation-owner-run.lock"
    fd=os.open(file,os.O_RDWR|os.O_CREAT|getattr(os,"O_NOFOLLOW",0)
               |getattr(os,"O_CLOEXEC",0),0o600)
    try:
        before=os.fstat(fd)
        after=_safe_stat(file,directory=False)
        if ((before.st_dev,before.st_ino)!=(after.st_dev,after.st_ino)
                or before.st_uid!=os.geteuid()
                or before.st_nlink!=1
                or stat.S_IMODE(before.st_mode)!=0o600):
            raise DataValidationError("N50 rotation lease unsafe")
        flock(fd,LOCK_EX|LOCK_NB)
        try:
            yield
        finally:
            flock(fd,LOCK_UN)
    finally:
        os.close(fd)


def _read_exact_claim(marker: Path, expected_sha: str) -> dict:
    """Read a canonical immutable owner claim, with its exact reviewed digest."""
    if type(expected_sha) is not str or _SHA.fullmatch(expected_sha) is None:
        raise DataValidationError("N50 invalid claim digest")
    before = _safe_stat(marker, directory=False)
    if not 1 <= before.st_size <= 1024:
        raise DataValidationError("N50 claim size")
    fd = os.open(marker, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
                 | getattr(os, "O_CLOEXEC", 0))
    with os.fdopen(fd, "rb") as stream:
        inside = os.fstat(stream.fileno())
        sig = lambda st: (st.st_dev, st.st_ino, st.st_uid, st.st_mode,
                          st.st_nlink, st.st_size, st.st_mtime_ns, st.st_ctime_ns)
        if (sig(inside) != sig(before) or inside.st_uid != os.geteuid()
                or inside.st_nlink != 1 or stat.S_IMODE(inside.st_mode) != 0o600):
            raise DataValidationError("N50 unsafe claim")
        raw = stream.read(1025)
        after = os.fstat(stream.fileno())
        if (len(raw) != before.st_size or sig(after) != sig(inside)
                or sig(marker.lstat()) != sig(inside)
                or sha256(raw).hexdigest() != expected_sha):
            raise DataValidationError("N50 changed claim")
    data = json.loads(raw.decode("ascii"))
    if (type(data) is not dict or data.get("status") != "claimed"
            or type(data.get("started_ms")) is not int
            or json.dumps(data, sort_keys=True, separators=(",", ":")).encode("ascii") != raw):
        raise DataValidationError("N50 malformed claim")
    return data


def _reviewed_prior_claim(marker: Path, *, old: dict, now: int,
                          expected_sha: str, not_before: int,
                          terminal_ms: int | None = None) -> bool:
    """Single explicitly reviewed recovery, preserving the original claim."""
    try:
        if (type(now) is not int or type(not_before) is not int
                or type(terminal_ms) is not int or terminal_ms <= 0
                or now - old["activated_at_ms"] < 48*_HOUR_MS or now < not_before):
            return False
        data = _read_exact_claim(marker, expected_sha)
        return (set(data) == {"started_ms", "status"}
                and old["activated_at_ms"] + MIN_ROTATION_AGE_MS <= data["started_ms"]
                <= terminal_ms <= not_before <= now)
    except (OSError, ValueError, TypeError, KeyError, UnicodeError, DataValidationError):
        return False


def _reviewed_previous_recovery(marker: Path, *, old: dict, now: int,
                                expected_sha: str, original_sha: str,
                                original_terminal_ms: int, terminal_ms: int,
                                not_before: int) -> bool:
    """D594: bind a SINGLE successor to both prior immutable claims.

    Accept the historical D591 claim schema as well as the newer E02 schema.
    No deletion, arbitrary 24h delay, recurring retry or reused expired scope.
    The administrative caller must prove both terminal outcomes and actual
    post-failure provider progress separately, and enforce the live guards.
    """
    try:
        if any(type(x) is not int for x in
               (now, original_terminal_ms, terminal_ms, not_before)):
            return False
        data = _read_exact_claim(marker, expected_sha)
        legacy = {"started_ms", "status", "prior_claim_sha256",
                  "prior_pointer_sha256", "not_before_ms"}
        if set(data) not in (legacy, legacy | {"reviewed_terminal_ms"}):
            return False
        return (data["prior_claim_sha256"] == original_sha
                and data["prior_pointer_sha256"] == old["pointer_sha256"]
                and type(data["not_before_ms"]) is int
                and ("reviewed_terminal_ms" not in data
                     or (type(data["reviewed_terminal_ms"]) is int
                         and data["reviewed_terminal_ms"] == original_terminal_ms))
                and original_terminal_ms <= data["not_before_ms"]
                <= data["started_ms"] <= terminal_ms < not_before <= now)
    except (OSError, ValueError, TypeError, KeyError, UnicodeError, DataValidationError):
        return False


def rotate_n50_ws_owner_epoch_once(
    *, state_directory:Path,epoch_root:Path,
    allow_private_rotation:bool=False,
    allow_public_network:bool=False,
    confirm_region_and_personal_research:bool=False,
    allow_private_manifest_write:bool=False,
    allow_private_ws_cache_write:bool=False,
    clock_ms:Callable[[],int]=lambda:time.time_ns()//1_000_000,
    reviewed_recovery_claim_sha256:str|None=None,
    recovery_not_before_ms:int|None=None,
    reviewed_recovery_terminal_ms:int|None=None,
    confirm_owner_reviewed_recovery:bool=False,
    reviewed_previous_recovery_sha256:str|None=None,
    reviewed_previous_recovery_terminal_ms:int|None=None,
    confirm_owner_reviewed_successor:bool=False,
    recovery_extended_window:bool=False,
    confirm_quiescent_prior_recovery:bool=False,
    resume_rate_limited_rank:bool=False,
) -> dict[str,Any]:
    out=_report("owner_optin_required")
    if not all((
        allow_private_rotation is True,
        allow_public_network is True,
        confirm_region_and_personal_research is True,
        allow_private_manifest_write is True,
        allow_private_ws_cache_write is True,
    )):
        return out
    out["status"]="n50_ws_rotation_preflight_abstain"
    successor=(reviewed_previous_recovery_sha256 is not None
               or reviewed_previous_recovery_terminal_ms is not None
               or confirm_owner_reviewed_successor is not False)
    if successor and (confirm_owner_reviewed_successor is not True
                      or confirm_owner_reviewed_recovery is not True
                      or type(reviewed_previous_recovery_sha256) is not str
                      or type(reviewed_previous_recovery_terminal_ms) is not int):
        out["status"]="n50_ws_reviewed_successor_optin_required"
        return out
    recovery=(successor or reviewed_recovery_claim_sha256 is not None or recovery_not_before_ms is not None
              or reviewed_recovery_terminal_ms is not None
              or confirm_owner_reviewed_recovery is not False)
    if (type(resume_rate_limited_rank) is not bool or
            (resume_rate_limited_rank and recovery and
             (not successor or not recovery_extended_window))):
        out["status"]="n50_ws_rank_resume_optin_required"
        return out
    if (type(confirm_quiescent_prior_recovery) is not bool
            or (confirm_quiescent_prior_recovery and
                (not recovery or successor or reviewed_recovery_terminal_ms is not None))):
        out["status"]="n50_ws_reviewed_recovery_optin_required"
        return out
    if recovery and (confirm_owner_reviewed_recovery is not True
                     or type(reviewed_recovery_claim_sha256) is not str
                     or type(recovery_not_before_ms) is not int
                     or (not confirm_quiescent_prior_recovery and
                         type(reviewed_recovery_terminal_ms) is not int)):
        out["status"]="n50_ws_reviewed_recovery_optin_required"
        return out
    if (type(recovery_extended_window) is not bool
            or (recovery_extended_window and not recovery)):
        out["status"]="n50_ws_reviewed_recovery_optin_required"
        return out
    if (os.name!="posix" or os.getuid()!=os.geteuid()
            or os.geteuid()==0 or not callable(clock_ms)):
        return out
    try:
        _owner_path(state_directory)
        _owner_path(epoch_root)
        if (epoch_root!=_OWNER_ROOT
                or not state_directory.is_relative_to(epoch_root)
                or epoch_root==state_directory):
            return out
        with _lock_rotation(state_directory):
            now=clock_ms()
            if type(now) is not int or now<=0:
                return out
            # The normal window is unchanged. An explicitly reviewed
            # recovery has a later bounded window, with worst-case GET budget
            # reserved before creating its immutable claim.
            phase=now%3_600_000
            latest = RECOVERY_LATEST_START_MS if recovery_extended_window else 120_000
            if not 60_000<=phase<=latest:
                out["status"]="n50_ws_rotation_outside_causal_window"
                return out
            old=None
            if (state_directory/FILE_NAME).exists() or (
                    state_directory/FILE_NAME).is_symlink():
                old=_read_bytes(state_directory)
                if now<old["activated_at_ms"]:
                    return out
                if now-old["activated_at_ms"]<MIN_ROTATION_AGE_MS:
                    out["status"]="n50_ws_rotation_not_due_no_get"
                    return out
            out["rotation_due"]=True
            # No extra attempt this same epoch. A 10006 or quota failure
            # is terminal for this cohort until human review; old WS data
            # remains intact and its 48h expiry fails closed to N2.
            cohort_id=(old["pointer_sha256"][:24] if old is not None
                       else "initial-bootstrap")
            marker=state_directory/(_ATTEMPT_PREFIX+cohort_id+".claim")
            claim={"started_ms":now,"status":"claimed"}
            if recovery:
                # Never remove a normal claim or relax the normal no-retry path.
                # The acquired owner lock is a conservative upper bound on
                # the previous rotation's protected work, not an exit time.
                # The caller must independently verify provider clearance,
                # other collector isolation and hold the history lease.
                reviewed_bound = now if confirm_quiescent_prior_recovery else reviewed_recovery_terminal_ms
                effective_not_before = now if confirm_quiescent_prior_recovery else recovery_not_before_ms
                if confirm_quiescent_prior_recovery and recovery_not_before_ms > now:
                    out["status"]="n50_ws_reviewed_recovery_preflight_denied_no_get"
                    return out
                if old is None or not _reviewed_prior_claim(
                    marker,old=old,now=now,expected_sha=reviewed_recovery_claim_sha256,
                    not_before=effective_not_before,
                    terminal_ms=reviewed_bound,
                ):
                    out["status"]="n50_ws_reviewed_recovery_preflight_denied_no_get"
                    return out
                marker=state_directory/(_RECOVERY_PREFIX+cohort_id+".claim")
                claim.update({"prior_claim_sha256":reviewed_recovery_claim_sha256,
                              "prior_pointer_sha256":old["pointer_sha256"],
                              "not_before_ms":recovery_not_before_ms})
                if confirm_quiescent_prior_recovery:
                    claim["prior_rotation_lock_reacquired_at_ms"] = now
                else:
                    claim["reviewed_terminal_ms"] = reviewed_recovery_terminal_ms
                out["reviewed_recovery"]=True
                out["prior_rotation_claim_preserved"]=True
                if successor:
                    if not _reviewed_previous_recovery(
                        marker, old=old, now=now,
                        expected_sha=reviewed_previous_recovery_sha256,
                        original_sha=reviewed_recovery_claim_sha256,
                        original_terminal_ms=reviewed_recovery_terminal_ms,
                        terminal_ms=reviewed_previous_recovery_terminal_ms,
                        not_before=recovery_not_before_ms,
                    ):
                        out["status"]="n50_ws_reviewed_successor_preflight_denied_no_get"
                        return out
                    marker=state_directory/(_SUCCESSOR_PREFIX+cohort_id+".claim")
                    claim.update({"prior_recovery_claim_sha256":reviewed_previous_recovery_sha256,
                                  "prior_recovery_terminal_ms":reviewed_previous_recovery_terminal_ms})
                    out["reviewed_successor"]=True
                    out["prior_recovery_claim_preserved"]=True
            if marker.exists() or marker.is_symlink():
                out["status"]="n50_ws_rotation_already_attempted_no_get"
                return out
            fd=os.open(marker,os.O_WRONLY|os.O_CREAT|os.O_EXCL
                       |getattr(os,"O_NOFOLLOW",0),0o600)
            with os.fdopen(fd,"wb") as stream:
                stream.write(json.dumps(
                    claim,
                    sort_keys=True,separators=(",",":"),
                ).encode("ascii"))
                stream.flush()
                os.fsync(stream.fileno())
            _safe_stat(marker,directory=False)
            out["attempt_claimed"]=True
            man=epoch_root/("j1-n50-ws-manifest-%013d"%now)
            ws=epoch_root/("j1-n50-ws-private-%013d"%now)
            for d in (man,ws):
                if d.exists() or d.is_symlink():
                    return out
            man.mkdir(mode=0o700)
            ws.mkdir(mode=0o700)
            _owner_path(man)
            _owner_path(ws)
            capture_rank = capture_and_seal_current_rank_once
            if resume_rate_limited_rank:
                from crypto_intelligence_agent.j1_rank_resume import capture_with_resume
                capture_rank = capture_with_resume
            rank=capture_rank(
                scope_directory=man,
                allow_public_network=True,
                confirm_region_and_personal_research=True,
                allow_private_manifest_write=True,
                clock_ms=clock_ms,
                **({"recovery_extended_window":True} if recovery_extended_window else {}),
            )
            out["rank_network_requests"]=rank.get("requests_attempted",0)
            if resume_rate_limited_rank:
                out["rank_rate_limit_retries"] = rank.get("rate_limit_retries", 0)
                out["rank_reused_validated_klines"] = rank.get("reused_validated_klines", 0)
            for key in ("rank_validated_kline_candidates", "rank_gapped_closed24h_candidates"):
                out[key]=rank.get(key)
            if rank.get("status")!="sealed_current_auto_rank_research_scope_only":
                out["status"]="n50_ws_rotation_rank_abstain_no_retry"
                for key in ("rank_failure_category","rank_diagnostic_category",
                            "rank_diagnostic_code","rank_attempted_candidate_count"):
                    out[key]=rank.get(key)
                return out
            if recovery_extended_window and rank.get("recovery_extended_window") is not True:
                out["status"]="n50_ws_recovery_capture_policy_mismatch"
                return out
            # Count/digest fields only; no public symbol, private path,
            # turnover or provider payload is sent to journald.
            for key in (
                "rank_closed_hour_end_ms",
                "rank_candidate_pool_count",
                "rank_complete_positive_24h_candidates",
                "rank_incomplete_24h_candidates",
                "rank_complete_zero_turnover_candidates",
                "rank_all_candidate_windows_complete24h",
                "rank_catalog_census_matches_before_after",
                "rank_candidate_pool_digest_sha256",
                "rank_digest_sha256",
            ):
                out[key]=rank[key]
            if (recovery_extended_window and
                    (type(rank.get("rank_closed_hour_end_ms")) is not int
                     or clock_ms() // _HOUR_MS * _HOUR_MS != rank["rank_closed_hour_end_ms"])):
                out["status"]="n50_ws_recovery_crossed_hour_before_metadata"
                return out
            catalog=cache_current_n50_ws_metadata_once(
                manifest_directory=man,
                ws_directory=ws,
                allow_public_network=True,
                confirm_region_and_personal_research=True,
                enable_n50_ws_metadata_capture=True,
                allow_private_manifest_read=True,
                allow_private_ws_cache_write=True,
                clock_ms=clock_ms,
            )
            out["metadata_network_requests"]=catalog.get("catalog_gets",0)
            if catalog.get("status")!="ws_metadata_owner_n50_cached_for_ws_research":
                out["status"]="n50_ws_rotation_metadata_abstain_no_retry"
                out["metadata_failure_category"]=catalog.get("failure_category")
                return out
            if (recovery_extended_window and
                    (type(rank.get("rank_closed_hour_end_ms")) is not int
                     or clock_ms() // _HOUR_MS * _HOUR_MS != rank["rank_closed_hour_end_ms"])):
                out["status"]="n50_ws_recovery_crossed_hour_before_activation"
                return out
            done=activate_n50_ws_epoch_once(
                state_directory=state_directory,
                manifest_directory=man,ws_directory=ws,
                current_at_ms=clock_ms(),
                allow_private_pointer_write=True,
                require_due_after_36h=True,
            )
            if done.status not in (
                "active_n50_ws_epoch_rotated",
                "active_n50_ws_epoch_bootstrapped",
            ):
                out["status"]="n50_ws_rotation_activation_abstain"
                return out
            out["new_epoch_activated"]=True
            out["ranked_scope_sha256"]=done.ranked_scope_sha256
            out["ws_metadata_sha256"]=done.ws_metadata_sha256
            out["status"]="n50_ws_epoch_rotation_complete"
            return out
    except (OSError,ValueError,TypeError,KeyError,RuntimeError,
            OverflowError,UnicodeError,DataValidationError):
        out["status"]="n50_ws_rotation_integrity_abstain"
        return out


def main(argv:list[str]|None=None)->int:
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--state-directory",type=Path,required=True)
    p.add_argument("--epoch-root",type=Path,required=True)
    p.add_argument("--allow-private-rotation",action="store_true")
    p.add_argument("--allow-public-network",action="store_true")
    p.add_argument("--confirm-region-and-personal-research",action="store_true")
    p.add_argument("--allow-private-manifest-write",action="store_true")
    p.add_argument("--allow-private-ws-cache-write",action="store_true")
    p.add_argument("--reviewed-recovery-claim-sha256")
    p.add_argument("--recovery-not-before-ms",type=int)
    p.add_argument("--reviewed-recovery-terminal-ms",type=int)
    p.add_argument("--confirm-owner-reviewed-recovery",action="store_true")
    p.add_argument("--reviewed-recovery-extended-window",action="store_true")
    p.add_argument("--reviewed-previous-recovery-sha256")
    p.add_argument("--reviewed-previous-recovery-terminal-ms",type=int)
    p.add_argument("--confirm-owner-reviewed-successor",action="store_true")
    p.add_argument("--resume-rate-limited-rank",action="store_true")
    a=p.parse_args(argv)
    report=rotate_n50_ws_owner_epoch_once(
        state_directory=a.state_directory,epoch_root=a.epoch_root,
        allow_private_rotation=a.allow_private_rotation,
        allow_public_network=a.allow_public_network,
        confirm_region_and_personal_research=a.confirm_region_and_personal_research,
        allow_private_manifest_write=a.allow_private_manifest_write,
        allow_private_ws_cache_write=a.allow_private_ws_cache_write,
        reviewed_recovery_claim_sha256=a.reviewed_recovery_claim_sha256,
        recovery_not_before_ms=a.recovery_not_before_ms,
        reviewed_recovery_terminal_ms=a.reviewed_recovery_terminal_ms,
        confirm_owner_reviewed_recovery=a.confirm_owner_reviewed_recovery,
        recovery_extended_window=a.reviewed_recovery_extended_window,
        reviewed_previous_recovery_sha256=a.reviewed_previous_recovery_sha256,
        reviewed_previous_recovery_terminal_ms=a.reviewed_previous_recovery_terminal_ms,
        confirm_owner_reviewed_successor=a.confirm_owner_reviewed_successor,
        resume_rate_limited_rank=a.resume_rate_limited_rank,
    )
    print(json.dumps(report,sort_keys=True,separators=(",",":"),ensure_ascii=True))
    return 0 if report["status"] in (
        "n50_ws_epoch_rotation_complete",
        "n50_ws_rotation_not_due_no_get",
        "n50_ws_rotation_already_attempted_no_get",
        "n50_ws_rotation_outside_causal_window",
    ) else 65


if __name__=="__main__":
    raise SystemExit(main())
