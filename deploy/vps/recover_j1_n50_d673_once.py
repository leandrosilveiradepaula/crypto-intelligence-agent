"""D673: one locally approved, bounded N50 WS recovery after D605 rank abstain.

Zero network IO in preflight. Only root TTY can arm a single event. Owner
retains existing D558 history lock and performs at most one reviewed rank.
No PAPER restart, live order path, profile mutation or fabricated candles.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import time

HOST = 'srv1319424'
OWNER = 'cia-probe'
PY = '/home/cia-probe/agent/ws-venv/bin/python'
SELF = Path('/usr/local/sbin/cia-j1-n50-d673-once')
BASE = Path('/opt/cia-collection-supervisor')
D594 = BASE / 'd594-repo'
D594_PIN = '47387b17fed372d58c3055a11e6a872f266e56cb'
D594_ROTATE_BLOB = 'ab54df1d55c5eb9a9597326d8b1cd59df70c3793'
D605 = Path('/opt/cia-n50-d605-repo')
D605_PIN = '6444567e3e0e4fa82c4f8c0f05d0d429703171c4'
POINTER = 'c33ae1f9d346064e49d3f1970e890f35f4ce7d64f2134bd40effcd25e1b6aaf6'
ORIGINAL_CLAIM = 'e70b773df6ab62c5bc960e8713abbcfd60550fb16ec4cb88cd81dad0dd827d0c'
ORIGINAL_STARTED = 1796850077705
ORIGINAL_TERMINAL = 1796850084154
POST_FAILURE_PROGRESS = 1797386433332
UNIT = 'cia-j1-n50-d673-reviewed-once'
MARKER = BASE / 'd673-reviewed-recovery-armed.json'
N2 = 'cia-j1-rest-hourly'
WS = 'cia-j1-n50-ws'
ROT = 'cia-j1-n50-ws-rotate'
OLD = 'cia-j1-n50-managed'
HOUR = 3_600_000
RECENT_PUBLIC_MAX_AGE_MS = 12 * HOUR
SHA40 = re.compile(r'[0-9a-f]{40}\Z')
COMPETITORS = (
    'cia-collection-supervisor.service',
    'cia-j3-research@*.service', 'cia-j3-history-*.service',
    N2 + '.service', WS + '.service', ROT + '.service', OLD + '.service',
    'agente-financeiro-admin-*.service',
)

class Denied(RuntimeError):
    pass

def require(ok, reason):
    if not ok:
        raise Denied(reason)

def now_ms():
    return time.time_ns() // 1_000_000

def next_target(now):
    require(type(now) is int and now > 0, 'bad_clock')
    return (now // HOUR + 1) * HOUR

def in_window(target, now):
    return (type(target) is int and target > 0 and target % HOUR == 0
            and type(now) is int and target + 60_000 <= now <= target + 112_000)

def emit(status, **details):
    print(json.dumps({'schema':'cia-j1-d673-reviewed-recovery-v1',
                      'status':status, 'orders_sent':False, **details},
                     sort_keys=True, separators=(',', ':')),flush=True)

def call(*argv, timeout=20, check=True, cwd=None):
    z=subprocess.run(argv, text=True, capture_output=True, timeout=timeout,
                     check=False, cwd=cwd)
    if check and z.returncode:
        raise Denied('external_command_failed')
    return z

def prop(unit, field):
    return call('/usr/bin/systemctl','show','-P',field,unit,timeout=12).stdout.strip()

def system(*args):
    return call('/usr/bin/systemctl',*args,timeout=35).stdout.strip()

def repo_verified(path, head, rel=None, blob=None):
    # Check full 40-character Git object IDs before shelling out. This
    # catches transcription errors even when CI cannot inspect private VPS.
    if rel is not None:
        require(type(blob) is str and SHA40.fullmatch(blob) is not None,
                'repo_component_pin_invalid')
    require(path.is_dir() and not path.is_symlink(), 'repo_missing')
    require(call('/usr/bin/git','-C',str(path),'rev-parse','HEAD').stdout.strip()==head,
            'repo_revision_changed')
    require(not call('/usr/bin/git','-C',str(path),'status','--porcelain').stdout.strip(),
            'repo_dirty')
    if rel is not None:
        require(call('/usr/bin/git','hash-object',str(path/rel)).stdout.strip()==blob,
                'repo_component_changed')

def file_secure(path, expected_blob):
    require(type(expected_blob) is str and SHA40.fullmatch(expected_blob),
            'missing_source_pin')
    require(path.absolute()==path and path.resolve(strict=True)==path,
            'unsafe_executable_path')
    st=path.lstat()
    require(stat.S_ISREG(st.st_mode) and st.st_uid==0 and st.st_nlink==1
            and not(st.st_mode & 0o022), 'unsafe_executable_owner')
    require(call('/usr/bin/git','hash-object',str(path)).stdout.strip()==expected_blob,
            'unexpected_executable_blob')

def root_preflight(expected_blob, *, strict_services=True):
    require(os.getuid()==os.geteuid()==0, 'root_required')
    require(os.uname().nodename==HOST, 'wrong_host')
    file_secure(SELF,expected_blob)
    repo_verified(D594,D594_PIN,'scripts/rotate_j1_n50_ws_epoch_once.py',D594_ROTATE_BLOB)
    repo_verified(D605,D605_PIN)
    require(call('/usr/bin/timedatectl','show','-p','NTPSynchronized',
                 '--value').stdout.strip()=='yes','clock_not_synced')
    if strict_services:
        for u in (WS,ROT,OLD):
            require(prop(u+'.timer','ActiveState')=='inactive'
                    and prop(u+'.timer','UnitFileState')=='disabled',
                    'ws_or_old_timer_not_quiescent')
        require(prop(N2+'.timer','ActiveState')=='active'
                and prop(N2+'.timer','UnitFileState')=='enabled',
                'n2_fallback_required')
        for u in (WS,ROT,OLD,N2):
            require(prop(u+'.service','ActiveState') in ('inactive','failed')
                    and prop(u+'.service','MainPID')=='0'
                    and prop(u+'.service','ControlPID')=='0',
                    'j1_service_busy')
        require(prop(WS+'.service','User')==OWNER
                and prop(WS+'.service','WorkingDirectory')==str(D605),
                'wrong_installed_ws_release')
    require(prop('cia-paper-research-d498.service','ActiveState')=='active'
            and prop('cia-paper-config-d498.service','ActiveState')=='active',
            'paper_or_panel_not_active')

def recent_public_progress(rows, now, expected_uid):
    """Proof from one authenticated PAPER unit journal, never from disk cache.

    This is evidence of a bounded PUBLIC REST call, not that N50 rank works.
    Check origin, timestamp, complete accounting and no live orders.
    """
    require(type(now) is int and now > ORIGINAL_TERMINAL
            and type(expected_uid) is int and expected_uid >= 0,
            'recent_public_witness_parameters_invalid')
    good=[]
    for row in rows:
        require(type(row) is dict, 'invalid_recent_journal_record')
        raw=row.get('MESSAGE')
        if (row.get('_SYSTEMD_UNIT')!='cia-paper-research-d498.service'
                or row.get('_TRANSPORT')!='stdout'
                or row.get('_UID')!=str(expected_uid)
                or type(raw) is not str):
            continue
        try:
            obj=json.loads(raw)
            ts=int(row['__REALTIME_TIMESTAMP'])//1000
        except (ValueError,TypeError,KeyError):
            continue
        if type(obj) is not dict or obj.get('status')!='d644_local_warmup_complete':
            continue
        gets=obj.get('snapshot_rest_gets')
        rest=obj.get('historical_rest_symbols')
        rolled=obj.get('historical_rolled_symbols')
        if (type(gets) is int and 1 <= gets <= 50
                and type(rest) is int and gets <= rest <= 50
                and type(rolled) is int and 0 <= rolled <= 50
                and rest + rolled == 50
                and obj.get('orders_sent') is False
                and ts > POST_FAILURE_PROGRESS
                and 0 <= now - ts <= RECENT_PUBLIC_MAX_AGE_MS):
            good.append(ts)
    require(bool(good), 'recent_public_progress_not_proven')
    return max(good)


def owner_uid():
    import pwd
    return pwd.getpwnam(OWNER).pw_uid


def original_log_archived(boot_table, cutoff=ORIGINAL_TERMINAL):
    """Allow only a fully pruned earlier boot, NEVER a partial failed log.

    The original claim and pointer must still pass the owner-side exact SHA
    checks. This accounts for journald retention without inventing a failure.
    """
    require(type(boot_table) is str and 0 < len(boot_table) <= 8000,
            'invalid_original_journal_boots')
    lines=boot_table.strip().splitlines()
    require(2 <= len(lines) <= 100 and lines[0].startswith('IDX BOOT ID'),
            'invalid_original_journal_boots')
    starts=[]
    for line in lines[1:]:
        m=re.fullmatch(
            r'\s*-?\d+\s+[0-9a-f]{32}\s+[A-Z][a-z]{2}\s+'
            r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) UTC\s+'
            r'[A-Z][a-z]{2}\s+\d{4}-\d{2}-\d{2} '
            r'\d{2}:\d{2}:\d{2} UTC\s*',line)
        require(m is not None,'invalid_original_journal_boots')
        try:
            t=int(datetime.strptime(
                m.group(1),'%Y-%m-%d %H:%M:%S'
            ).replace(tzinfo=timezone.utc).timestamp()*1000)
        except ValueError:
            raise Denied('invalid_original_journal_boots') from None
        starts.append(t)
    require(type(cutoff) is int and cutoff >= ORIGINAL_TERMINAL,
            'invalid_original_journal_cutoff')
    # Retention can advance beyond the initial public progress as well.
    return min(starts) > cutoff and min(starts) <= now_ms()


def journal_proofs():
    def entries(unit, after, before):
        z=call('/usr/bin/journalctl','--no-pager','-u',unit,'--since',after,
               '--until',before,'-o','json',timeout=20)
        result=[]
        for line in z.stdout.splitlines():
            try:
                item=json.loads(line)
                result.append((int(item['__REALTIME_TIMESTAMP'])//1000,
                               item.get('MESSAGE','')))
            except (ValueError, TypeError, KeyError):
                raise Denied('invalid_journal_evidence')
        return result
    original=entries(ROT+'.service','2026-12-09 21:01:14 UTC',
                     '2026-12-09 21:01:27 UTC')
    accepted=False
    terminal=False
    for t,msg in original:
        try:
            j=json.loads(msg)
        except ValueError:
            j=None
        if (isinstance(j,dict)
                and j.get('status')=='n50_ws_rotation_rank_abstain_no_retry'
                and j.get('attempt_claimed') is True
                and j.get('rank_network_requests')==4
                and j.get('new_epoch_activated') is False
                and j.get('old_epoch_preserved') is True
                and j.get('orders_sent') is False
                and ORIGINAL_STARTED <= t <= ORIGINAL_TERMINAL):
            accepted=True
        if (t==ORIGINAL_TERMINAL
                and 'Failed with result' in msg
                and 'exit-code' in msg):
            terminal=True
    boots=None
    if not (accepted and terminal):
        # An incomplete surviving original log can NEVER be promoted.
        require(not original,'original_rotation_terminal_not_proven')
        boots=call('/usr/bin/journalctl','--no-pager','--list-boots',
                   timeout=15).stdout
        require(original_log_archived(boots),
                'original_rotation_terminal_not_proven')
        # Owner _owner_probe independently checks the original exact SHA256
        # claim and pointer, preserves them, and prohibits any prior reviewed
        # attempt. The initial paper post-failure record remains mandatory.
    progress=entries('cia-paper-research-d498.service',
                     '2026-12-16 02:00:20 UTC','2026-12-16 02:00:44 UTC')
    healthy=False
    for t,msg in progress:
        try: j=json.loads(msg)
        except ValueError: continue
        if (isinstance(j,dict) and t==POST_FAILURE_PROGRESS
                and j.get('status')=='d644_local_warmup_complete'
                and j.get('snapshot_rest_gets')==1
                and j.get('historical_rest_symbols')==1
                and j.get('orders_sent') is False):
            healthy=True
    if not healthy:
        # Same retention policy for the historical *first* D644 progress:
        # never forgive a partial surviving record, and only if the
        # original ranked-log evidence is ALSO completely archived.
        require(not progress and boots is not None
                and original_log_archived(boots,POST_FAILURE_PROGRESS),
                'post_failure_public_progress_not_proven')
    now=now_ms()
    require(type(now) is int and now >= POST_FAILURE_PROGRESS,
            'recent_public_clock_invalid')
    since=datetime.fromtimestamp(
        max(ORIGINAL_TERMINAL+1,now-RECENT_PUBLIC_MAX_AGE_MS)//1000,
        timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')
    z=call('/usr/bin/journalctl','--no-pager','-u',
           'cia-paper-research-d498.service','--since',since,
           '-o','json',timeout=20)
    require(0 < len(z.stdout) <= 250_000,
            'recent_public_journal_unavailable')
    recent=[]
    for line in z.stdout.splitlines():
        try:
            recent.append(json.loads(line))
        except (ValueError,TypeError):
            raise Denied('invalid_recent_journal_record') from None
    return recent_public_progress(recent,now,owner_uid())

def competitors_empty():
    z=call('/usr/bin/systemctl','list-units','--type=service',
           '--state=active,activating,deactivating','--no-legend','--plain',
           *COMPETITORS, timeout=15)
    return not z.stdout.strip()

def reviewed_history_guard(runner, now):
    """Isolate a terminal historical no-progress from one N50 rank recovery.

    D558 tracks a historical 5m trade/mark campaign, not the N50 hour-rank.
    Its terminal 'no_progress' (no explicit 10006 pause) does not itself
    imply a venue-wide stop. Never change its on-disk state or review.
    Still validate any existing D592 immutable receipt, preserve D558 lock,
    respect block_rest/cooldown, and require separate provider journal proof.
    """
    from crypto_intelligence_agent.j3_independent_mark_d592 import (
        read_review, effective_state)
    state = runner.read_state()
    review = read_review(runner.STATE, state)
    if review is not None:
        state = effective_state(review, state)
    if state.mode in ('ready', 'complete'):
        return runner.rest_allowed(state, now)
    if state.mode != 'halted' or state.reason != 'no_progress':
        return False
    # The root arm/execute paths require a NEW authenticated PAPER GET
    # younger than RECENT_PUBLIC_MAX_AGE_MS, in addition to the immutable
    # historical event. This owner-only guard does not bypass that root proof.
    # A PAPER GET never certifies N50 rank or resets the historical campaign.
    # The root paths also recheck exact journald timestamps,
    # original claim, one-shot marker, unit isolation and owner lease.
    c = state.coverage
    return (type(now) is int
            and POST_FAILURE_PROGRESS <= now
            and state.block_rest is False
            and 0 <= state.updated_ms <= now
            and state.not_before_ms <= now
            and c.mark_gaps == 0
            and 0 <= c.trade_saved < c.trade_expected
            and 0 <= c.mark_saved < c.mark_expected
            and runner.rest_allowed(state, now))


def owner_program(mode, target):
    # This branch is invoked as cia-probe by the root-only process.
    import pwd
    require(os.geteuid()==os.getuid()==pwd.getpwnam(OWNER).pw_uid,
            'owner_identity_required')
    sys.path.insert(0,str(D594))
    from scripts import run_j3_local_supervisor_d558 as runner
    from crypto_intelligence_agent.j1_n50_ws_epoch_rotation import (
        _OWNER_ROOT, _read_bytes, load_active_n50_ws_epoch)
    from scripts.rotate_j1_n50_ws_epoch_once import (
        _reviewed_prior_claim, _read_exact_claim, rotate_n50_ws_owner_epoch_once)
    active=_OWNER_ROOT/'active'
    with runner.history_lease():
        if mode=='_owner_quiet':
            return {'status':'history_lease_free_no_get','orders_sent':False}
        now=now_ms()
        cohort=POINTER[:24]
        claim=active/('rotation-attempt-'+cohort+'.claim')
        reviewed=active/('rotation-reviewed-recovery-'+cohort+'.claim')
        if mode=='_owner_new':
            data=_read_bytes(active)
            require(data['pointer_sha256']!=POINTER,'new_pointer_not_activated')
            obj=load_active_n50_ws_epoch(
                state_directory=active,current_at_ms=now,
                allow_private_pointer_read=True)
            require(obj.status=='active_n50_ws_epoch_revalidated',
                    'new_epoch_owner_validation_failed')
            original=_read_exact_claim(claim,ORIGINAL_CLAIM)
            require(original.get('started_ms')==ORIGINAL_STARTED,
                    'original_claim_mutated')
            raw=reviewed.read_bytes()
            digest=__import__('hashlib').sha256(raw).hexdigest()
            saved=_read_exact_claim(reviewed,digest)
            require(saved.get('prior_claim_sha256')==ORIGINAL_CLAIM
                    and saved.get('prior_pointer_sha256')==POINTER
                    and saved.get('reviewed_terminal_ms')==ORIGINAL_TERMINAL,
                    'reviewed_claim_binding_changed')
            return {'status':'new_epoch_owner_validated',
                    'pointer_sha256':data['pointer_sha256'],
                    'claim_sha256':digest,'orders_sent':False}
        old=_read_bytes(active)
        require(old['pointer_sha256']==POINTER, 'owner_pointer_changed')
        require(_reviewed_prior_claim(
            claim, old=old, now=now, expected_sha=ORIGINAL_CLAIM,
            not_before=POST_FAILURE_PROGRESS, terminal_ms=ORIGINAL_TERMINAL),
            'original_claim_not_reviewable')
        # The installed D594 reviewed recovery applies D592 before the REST
        # permit decision. Keep that exact, immutable receipt verification;
        # never force a halted provider state into ready unconditionally.
        require(reviewed_history_guard(runner, now),
                'market_collection_guard_closed')
        require(mode in ('_owner_probe','_owner_capture'),
                'unknown_owner_mode')
        require(not reviewed.exists() and not reviewed.is_symlink(),
                'prior_reviewed_recovery_exists')
        if mode=='_owner_probe':
            return {'status':'owner_reviewed_candidate_validated_no_get',
                    'pointer_sha256':POINTER,'claim_sha256':ORIGINAL_CLAIM,
                    'orders_sent':False}
        require(type(target) is int and in_window(target,now),
                'capture_outside_causal_window')
        from scripts.preflight_j1_n50_ws_systemd import (
            n50_ws_systemd_isolation)
        p=n50_ws_systemd_isolation(require_old_collectors_quiesced=True)
        require(p.get('status')=='old_collectors_quiesced_preflight_only'
                and p.get('n2_quiesced') is True
                and p.get('orders_sent') is False,
                'ws_owner_isolation_not_proven')
        require(competitors_empty(),'concurrent_collector')
        return rotate_n50_ws_owner_epoch_once(
            state_directory=active, epoch_root=_OWNER_ROOT,
            allow_private_rotation=True, allow_public_network=True,
            confirm_region_and_personal_research=True,
            allow_private_manifest_write=True,
            allow_private_ws_cache_write=True,
            reviewed_recovery_claim_sha256=ORIGINAL_CLAIM,
            recovery_not_before_ms=POST_FAILURE_PROGRESS,
            reviewed_recovery_terminal_ms=ORIGINAL_TERMINAL,
            confirm_owner_reviewed_recovery=True)

def owner(mode, target=None, timeout=30, allow_dataerr=False):
    argv=['/usr/sbin/runuser','-u',OWNER,'--',PY,'-I','-B',str(SELF),mode]
    if target is not None:
        argv+=['--target-ms',str(target)]
    result=call(*argv,timeout=timeout,check=False)
    require(result.returncode in (0, 65)
            and 0 < len(result.stdout) <= 10000, 'owner_run_or_output_failed')
    try: data=json.loads(result.stdout)
    except ValueError: raise Denied('owner_json_invalid') from None
    require(type(data) is dict and data.get('orders_sent') is False,
            'owner_contract_invalid')
    if result.returncode == 65 and not allow_dataerr:
        # Return a bounded, internal denial category, never raw stderr or
        # owner-file content. Do not reinterpret the failed probe as approval.
        reason=data.get('reason')
        if (data.get('status')=='not_confirmed' and type(reason) is str
                and reason in ('market_collection_guard_closed',
                               'original_claim_not_reviewable',
                               'prior_reviewed_recovery_exists',
                               'owner_pointer_changed',
                               'owner_identity_required',
                               'owner_claim_or_market_guard_not_ready')):
            raise Denied('owner_'+reason)
        raise Denied('owner_run_or_output_failed')
    return result.returncode,data

def restore_n2():
    system('enable','--now',N2+'.timer')
    require(prop(N2+'.timer','ActiveState')=='active'
            and prop(N2+'.timer','UnitFileState')=='enabled',
            'n2_rollback_unconfirmed')

def cutover(expected_blob):
    phase=now_ms()%HOUR
    if phase < 180000:
        time.sleep(min(180,(180000-phase)/1000+1))
    phase=now_ms()%HOUR
    require(180000 <= phase < 3480000,
            'cutover_window_not_safe')
    root_preflight(expected_blob,strict_services=True)
    require(competitors_empty(),'cutover_competitor')
    call('/usr/bin/systemd-analyze','verify',
         '/etc/systemd/system/cia-j1-n50-ws.service',
         '/etc/systemd/system/cia-j1-n50-ws.timer',
         '/etc/systemd/system/cia-j1-n50-ws-rotate.timer', timeout=25)
    system('disable','--now',N2+'.timer')
    try:
        for u in (N2,WS,OLD):
            state=prop(u+'.service','ActiveState')
            require(state in ('inactive','failed')
                    and prop(u+'.service','MainPID')=='0',
                    'cutover_service_busy')
            if state=='failed':system('reset-failed',u+'.service')
        # Python -I deliberately excludes cwd from sys.path. Import the
        # already hash-pinned D605 checkout explicitly, not via -m in -I.
        preflight_code = (
            'import sys;sys.path.insert(0,'+repr(str(D605))+');'
            'from scripts.preflight_j1_n50_ws_systemd import main;'
            'raise SystemExit(main(["--require-old-collectors-quiesced"]))'
        )
        proof=call('/usr/sbin/runuser','-u',OWNER,'--',PY,'-I','-B',
                   '-c',preflight_code,timeout=25)
        pre=json.loads(proof.stdout)
        require(pre.get('status')=='old_collectors_quiesced_preflight_only'
                and pre.get('n2_quiesced') is True
                and pre.get('orders_sent') is False,
                'cutover_preflight_denied')
        system('enable','--now',WS+'.timer')
        system('enable','--now',ROT+'.timer')
        require(all(prop(u+'.timer','ActiveState')=='active'
                    and prop(u+'.timer','UnitFileState')=='enabled'
                    for u in (WS,ROT))
                and prop(N2+'.timer','ActiveState')=='inactive',
                'cutover_readback_failed')
    except Exception:
        system('disable','--now',ROT+'.timer')
        system('disable','--now',WS+'.timer')
        restore_n2()
        raise

def execute(target, expected_blob):
    require(in_window(target,now_ms()),'execution_missed_window')
    require(re.fullmatch('[0-9a-f]{32}',os.environ.get('INVOCATION_ID','')) is not None,
            'transient_unit_required')
    require(prop(UNIT+'.service','InvocationID')==os.environ.get('INVOCATION_ID'),
            'wrong_systemd_invocation')
    root_preflight(expected_blob)
    require(MARKER.is_file() and not MARKER.is_symlink(),
            'reviewed_marker_missing')
    marker_stat=MARKER.stat()
    require(marker_stat.st_uid==0 and stat.S_IMODE(marker_stat.st_mode)==0o600,
            'unsafe_reviewed_marker')
    marker=json.loads(MARKER.read_text(encoding='ascii'))
    require(marker=={'schema':'d673-one-shot','target_ms':target,
                     'expected_blob':expected_blob,
                     'old_pointer_sha256':POINTER,
                     'old_claim_sha256':ORIGINAL_CLAIM},
            'wrong_reviewed_marker')
    journal_proofs()
    require(competitors_empty(),'active_collector')
    require(owner('_owner_probe')[1].get('status')=='owner_reviewed_candidate_validated_no_get',
            'owner_preflight_unconfirmed')
    emit('reviewed_recovery_started',original_claim_preserved=True)
    attempted=False
    returned=False
    result=None
    try:
        system('disable','--now',N2+'.timer')
        require(prop(N2+'.timer','ActiveState')=='inactive',
                'n2_did_not_stop')
        if prop(N2+'.service','ActiveState')=='failed':
            system('reset-failed',N2+'.service')
        attempted=True
        code,result=owner('_owner_capture',target,timeout=1000,allow_dataerr=True)
        returned=True
        emit('capture_finished',result_status=result.get('status'),
             new_epoch_activated=result.get('new_epoch_activated'),
             rank_network_requests=result.get('rank_network_requests'),
             rank_failure_category=result.get('rank_failure_category'))
    finally:
        # A failed capture call does not prove its children have stopped.
        # Reconcile the existing owner lock BEFORE enabling fallback N2.
        # If reconciliation is unavailable, fail closed and require local
        # review rather than running two collectors concurrently.
        if attempted:
            require(owner('_owner_quiet')[1].get('status')=='history_lease_free_no_get',
                    'owner_lease_not_free_fallback_requires_review')
        restore_n2()
        emit('n2_fallback_restored')
        if attempted and not returned:
            raise Denied('capture_unconfirmed_n2_safely_restored')
    require(code==0 and result.get('status')=='n50_ws_epoch_rotation_complete'
            and result.get('reviewed_recovery') is True
            and result.get('prior_rotation_claim_preserved') is True
            and result.get('new_epoch_activated') is True
            and result.get('orders_sent') is False,
            'rank_failed_stay_on_n2')
    new=owner('_owner_new')[1]
    require(new.get('status')=='new_epoch_owner_validated',
            'new_epoch_unverified')
    emit('fresh_epoch_verified',first_close_verified=False,
         new_pointer_sha256=new['pointer_sha256'])
    cutover(expected_blob)
    emit('n50_ws_timers_enabled',first_close_verified=False,
         paper_motor_preserved=True,live_orders_sent=False)

def arm(expected_blob):
    require(sys.stdin.isatty() and sys.stdout.isatty(),
            'local_root_tty_required')
    root_preflight(expected_blob)
    journal_proofs()
    require(competitors_empty(),'active_collector')
    require(prop(UNIT+'.timer','LoadState')=='not-found'
            and prop(UNIT+'.service','LoadState')=='not-found',
            'reviewed_unit_already_exists')
    require(not MARKER.exists() and not MARKER.is_symlink(),
            'd673_already_armed_or_attempted')
    _,proof=owner('_owner_probe')
    require(proof.get('status')=='owner_reviewed_candidate_validated_no_get',
            'owner_claim_or_market_guard_not_ready')
    target=next_target(now_ms())
    dt=datetime.fromtimestamp((target+80_000)/1000,timezone.utc)
    event=dt.strftime('%Y-%m-%d %H:%M:%S UTC')
    fd=os.open(MARKER,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,'w',encoding='ascii') as out:
        json.dump({'schema':'d673-one-shot','target_ms':target,'expected_blob':expected_blob,
                   'old_pointer_sha256':POINTER,'old_claim_sha256':ORIGINAL_CLAIM},
                  out,sort_keys=True)
        out.flush();os.fsync(out.fileno())
    dfd=os.open(BASE,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(dfd)
    finally:os.close(dfd)
    call('/usr/bin/systemd-run','--unit='+UNIT,'--on-calendar='+event,
         '--timer-property=AccuracySec=1s',
         '--timer-property=RandomizedDelaySec=0',
         '--timer-property=Persistent=no','--property=Type=oneshot',
         '--property=TimeoutStartSec=1800',
         '--property=KillMode=control-group','--property=NoNewPrivileges=yes',
         '/usr/bin/python3','-I','-B',str(SELF),'_execute',
         '--target-ms',str(target),'--expected-blob',expected_blob,
         timeout=25)
    require(prop(UNIT+'.timer','ActiveState')=='active'
            and prop(UNIT+'.timer','UnitFileState') in ('transient', 'static'),
            'transient_timer_not_confirmed')
    emit('one_reviewed_recovery_armed',calendar_utc=event,
         original_claim_preserved=True,network_requests=0,
         capture_executed=False)

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=('arm','_execute','_owner_probe',
                                   '_owner_capture','_owner_quiet','_owner_new'))
    p.add_argument('--target-ms',type=int)
    p.add_argument('--expected-blob')
    args=p.parse_args(argv)
    try:
        if args.mode.startswith('_owner_'):
            result=owner_program(args.mode,args.target_ms)
            print(json.dumps(result,sort_keys=True))
            return 0 if result.get('status') in (
                'owner_reviewed_candidate_validated_no_get',
                'history_lease_free_no_get','new_epoch_owner_validated',
                'n50_ws_epoch_rotation_complete') else 65
        require(args.expected_blob is not None,'pin_required')
        require(os.getuid()==os.geteuid()==0,'local_root_required')
        os.umask(0o077)
        if args.mode=='arm':
            require(args.target_ms is None,'no_target_on_arm')
            arm(args.expected_blob)
        else:
            require(type(args.target_ms) is int,'target_required')
            execute(args.target_ms,args.expected_blob)
        return 0
    except Exception as exc:
        emit('not_confirmed',reason=(str(exc) if type(exc) is Denied
                                     else type(exc).__name__))
        return 65

if __name__ == '__main__':
    raise SystemExit(main())
