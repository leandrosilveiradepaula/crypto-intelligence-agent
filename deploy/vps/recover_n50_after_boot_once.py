"""Immediate, owner-locked N50 recovery after verified VPS reboot.

One public research attempt; no financial orders. This coordinator must be
reviewed and tested on the exact staged trees before it can be executed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import pwd
import re
import signal
import stat
import subprocess
import sys
import time
from datetime import datetime,timezone

OWNER='cia-probe'
PY='/home/cia-probe/agent/ws-venv/bin/python'
REPO=Path('/opt/cia-collection-supervisor/d675-n50-recovery-repo')
READER=Path('/opt/cia-n50-d674-reader-repo')
REPO_PIN='abf45c0934208df9ff729e93624b8a533d51152e'
READER_PIN='6532c8f00877bcdb2645155ed4d5b186ec01395a'
REPO_TREE='942a7911a94852fd2fa0d237a1440311ebf6ad97'
READER_TREE='b976a700903f503fe8514b23e2fd521e1beb809f'
SELECTOR=Path('/opt/cia-collection-supervisor/run_j3_stable_collector.py')
SELECTOR_SHA='80dc0a752e798e7febc2c78e2d05d5997bf33ab1cedea99b2a4428bd2640acfb'
POINTER='6ff49335847607d614899331ec5fba0900de9558a03617f633ea836159d34dd0'
CLAIM='325082fef051d9521188bfae887c0b035f48c3e9cd3142d2daa4722c53433785'
STARTED=1797879676798
ACTIVE=Path('/home/cia-probe/agent/j1-n50-ws-epochs/active')
ROOT=ACTIVE.parent
PROOF=Path('/opt/cia-collection-supervisor/d675-after-boot-proof.json')
CTL='/usr/bin/systemctl'
WS='cia-j1-n50-ws'
ROT='cia-j1-n50-ws-rotate'
N2='cia-j1-rest-hourly'
SUP='cia-collection-supervisor'
DROP_WS=Path('/etc/systemd/system/cia-j1-n50-ws.service.d/96-cia-d675-reader.conf')
DROP_ROT=Path('/etc/systemd/system/cia-j1-n50-ws-rotate.service.d/96-cia-d675-rotate.conf')


class Stop(RuntimeError): pass
def require(ok, reason):
    if not ok: raise Stop(reason)


def call(*args, timeout=20):
    result=subprocess.run(args,capture_output=True,text=True,timeout=timeout,check=True)
    return result.stdout.strip()


def show(unit, key): return call(CTL,'show','-P',key,unit)
def sysctl(*args): return call(CTL,*args,timeout=40)


def boot_ms():
    rows=Path('/proc/stat').read_text().splitlines()
    rows=[x for x in rows if x.startswith('btime ')]
    require(len(rows)==1 and rows[0].split()[1].isdigit(),'boot_time_unavailable')
    return int(rows[0].split()[1])*1000


def provider_progress(raw, uid, now, boot):
    """Authenticated post-boot PAPER public GET; no symbol or payload output."""
    require(type(raw) is str and len(raw)<=2_000_000,'journal_unavailable')
    good=[]
    for line in raw.splitlines():
        try:
            row=json.loads(line)
            if (row.get('_SYSTEMD_UNIT')!='cia-paper-research-d498.service'
                    or row.get('_TRANSPORT')!='stdout' or row.get('_UID')!=str(uid)):
                continue
            item=json.loads(row['MESSAGE']); at=int(row['__REALTIME_TIMESTAMP'])//1000
            if (type(item) is dict and item.get('status')=='d644_local_warmup_complete'
                    and type(item.get('snapshot_rest_gets')) is int
                    and 1<=item['snapshot_rest_gets']<=50
                    and type(item.get('historical_rest_symbols')) is int
                    and type(item.get('historical_rolled_symbols')) is int
                    and item['snapshot_rest_gets']<=item['historical_rest_symbols']<=50
                    and item['historical_rest_symbols']+item['historical_rolled_symbols']==50
                    and item['historical_rolled_symbols']>=0
                    and item.get('orders_sent') is False and boot<=at<=now
                    and now-at<=12*3_600_000): good.append(at)
        except (ValueError,TypeError,KeyError,AttributeError): continue
    require(bool(good),'post_boot_public_progress_unverified')
    return max(good)


def write_exclusive(path, raw, mode=0o644):
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,mode)
    try:
        os.fchmod(fd,mode)
        with os.fdopen(fd,'wb',closefd=False) as f:
            f.write(raw);f.flush();os.fsync(fd)
    finally: os.close(fd)
    fd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try: os.fsync(fd)
    finally: os.close(fd)


def owner_capture():
    require(os.getuid()==os.geteuid()==pwd.getpwnam(OWNER).pw_uid,'owner_required')
    st=PROOF.lstat()
    require(stat.S_ISREG(st.st_mode) and st.st_uid==0 and st.st_nlink==1
            and stat.S_IMODE(st.st_mode)==0o644 and not PROOF.is_symlink(),'proof_file_unsafe')
    proof=json.loads(PROOF.read_text('ascii'))
    now=time.time_ns()//1_000_000
    require(type(proof) is dict and set(proof)=={'boot_ms','progress_ms','created_ms','pointer','claim','code_sha256'}
            and proof['pointer']==POINTER and proof['claim']==CLAIM
            and hashlib.sha256(Path(__file__).read_bytes()).hexdigest()==proof['code_sha256']
            and proof['boot_ms']==boot_ms() and STARTED<proof['boot_ms']
            and proof['boot_ms']<=proof['progress_ms']<=proof['created_ms']<=now
            and now-proof['created_ms']<=120_000,'proof_invalid_or_stale')
    sys.path.insert(0,str(REPO))
    from scripts import run_j3_local_supervisor_d558 as runner
    from scripts import rotate_j1_n50_ws_epoch_once as rot
    from crypto_intelligence_agent.j1_n50_ws_epoch_rotation import _read_bytes
    from crypto_intelligence_agent.j3_independent_mark_d592 import read_review,effective_state
    with runner.history_lease():
        state=runner.read_state();review=read_review(runner.STATE,state)
        if review is not None: state=effective_state(review,state)
        require(runner.rest_allowed(state,now),'provider_guard_closed')
        require(_read_bytes(ACTIVE)['pointer_sha256']==POINTER,'pointer_changed')
        require(show(N2+'.timer','ActiveState')=='active'
                and show(N2+'.timer','UnitFileState')=='enabled'
                and n2_next_ms()>((now//3_600_000+1)*3_600_000)
                and show(N2+'.service','ActiveState') in ('inactive','failed')
                and show('cia-j1-n50-managed.timer','ActiveState')=='inactive'
                and show('cia-j1-n50-managed.timer','UnitFileState')=='disabled'
                and show('cia-j1-n50-managed.service','ActiveState') in ('inactive','failed'),
                'collectors_not_quiescent')
        result=rot.rotate_n50_ws_owner_epoch_once(
            state_directory=ACTIVE,epoch_root=ROOT,allow_private_rotation=True,
            allow_public_network=True,confirm_region_and_personal_research=True,
            allow_private_manifest_write=True,allow_private_ws_cache_write=True,
            reviewed_recovery_claim_sha256=CLAIM,recovery_not_before_ms=proof['progress_ms'],
            confirm_owner_reviewed_recovery=True,confirm_quiescent_prior_recovery=True,
            recovery_extended_window=True)
    return result


def n2_next_ms():
    raw=show(N2+'.timer','NextElapseUSecRealtime')
    return int(datetime.strptime(raw,'%a %Y-%m-%d %H:%M:%S UTC')
               .replace(tzinfo=timezone.utc).timestamp()*1000)


def verify_checkout(path,pin,tree,entry):
    require(hashlib.sha256(SELECTOR.read_bytes()).hexdigest()==SELECTOR_SHA,
            'selector_changed')
    code=("import runpy,sys;from pathlib import Path;v=runpy.run_path(sys.argv[1]);"
          "f=v['verify_checkout'];f.__globals__['ENTRY']=sys.argv[5];"
          "f(Path(sys.argv[2]),{'commit':sys.argv[3],'tree':sys.argv[4]},0)")
    call('/usr/sbin/runuser','-u',OWNER,'--',PY,'-I','-B','-c',code,
         str(SELECTOR),str(path),pin,tree,entry,timeout=60)


def verify_reader_epoch(result):
    code=("import json,sys,time;from pathlib import Path;sys.path.insert(0,sys.argv[1]);"
          "from crypto_intelligence_agent.j1_n50_ws_epoch_rotation import load_active_n50_ws_epoch;"
          "x=load_active_n50_ws_epoch(state_directory=Path(sys.argv[2]),"
          "current_at_ms=time.time_ns()//1000000,allow_private_pointer_read=True);"
          "print(json.dumps(x.sanitized_report(),sort_keys=True))")
    raw=call('/usr/sbin/runuser','-u',OWNER,'--',PY,'-I','-B','-c',code,
             str(READER),str(ACTIVE),timeout=45)
    report=json.loads(raw)
    require(report.get('status')=='active_n50_ws_epoch_revalidated'
            and report.get('ranked_scope_sha256')==result.get('ranked_scope_sha256')
            and report.get('ws_metadata_sha256')==result.get('ws_metadata_sha256')
            and report.get('orders_sent') is False,'reader_epoch_unverified')


def preflight():
    require(os.getuid()==os.geteuid()==0,'root_required')
    require(os.uname().nodename=='srv1319424','wrong_host')
    # git status must not rewrite the root-owned staged index with the
    # broker's group-writable umask before the owner verifies the tree.
    os.environ['GIT_OPTIONAL_LOCKS']='0'
    now=time.time_ns()//1_000_000; boot=boot_ms()
    require(STARTED<boot<=now,'post_claim_reboot_unverified')
    uptime=float(Path('/proc/uptime').read_text().split()[0])
    require(abs((now-boot)-int(uptime*1000))<=5000,'boot_clock_inconsistent')
    require(call('/usr/bin/timedatectl','show','-p','NTPSynchronized','--value')=='yes',
            'clock_not_synchronized')
    for path,pin,tree,entry in ((REPO,REPO_PIN,REPO_TREE,'scripts/run_j3_local_supervisor_d558.py'),
                                (READER,READER_PIN,READER_TREE,'scripts/run_j1_n50_ws_owner_active_once.py')):
        require(call('/usr/bin/git','-C',str(path),'rev-parse','HEAD')==pin
                and not call('/usr/bin/git','-C',str(path),'status','--porcelain'),
                'staged_tree_changed')
        verify_checkout(path,pin,tree,entry)
    for timer in (N2+'.timer',SUP+'.timer'):
        require(show(timer,'ActiveState')=='active' and show(timer,'UnitFileState')=='enabled',
                'fallback_or_supervisor_not_active')
    require(n2_next_ms()>((now//3_600_000+1)*3_600_000),
            'fallback_timer_may_overlap')
    require(show(N2+'.timer','Persistent')=='no'
            and show(N2+'.timer','AccuracyUSec')=='1s'
            and show(N2+'.timer','RandomizedDelayUSec')=='0'
            and show(N2+'.timer','TimersCalendar').startswith(
                '{ OnCalendar=*-*-* *:02:00 UTC ; next_elapse='),
            'fallback_timer_contract_changed')
    for timer in (WS+'.timer',ROT+'.timer'):
        require(show(timer,'ActiveState')=='inactive' and show(timer,'UnitFileState')=='disabled',
                'n50_already_selected')
    for timer,calendar in ((WS+'.timer','*-*-* *:59:30 UTC'),
                           (ROT+'.timer','*-*-* *:01:15 UTC')):
        require(show(timer,'Persistent')=='no' and show(timer,'AccuracyUSec')=='1s'
                and show(timer,'RandomizedDelayUSec')=='0'
                and show(timer,'TimersCalendar')=='{ OnCalendar='+calendar+' ; next_elapse=(null) }',
                'n50_timer_contract_changed')
    for service in (N2+'.service',SUP+'.service',WS+'.service',ROT+'.service',
                    'cia-j1-n50-managed.service'):
        require(show(service,'ActiveState') in ('inactive','failed') and show(service,'MainPID')=='0',
                'collector_busy')
    competing=call(CTL,'list-units','--type=service','--state=active,activating,deactivating',
                   '--no-legend','--plain','cia-j3-research@*.service',
                   'cia-j3-history-*.service','agente-financeiro-admin-*.service')
    cgroups=Path('/proc/self/cgroup').read_text()
    own=re.findall(r'agente-financeiro-admin-[0-9a-f]{32}\.service',cgroups)
    own=set(own)
    for row in competing.splitlines():
        unit=row.strip().split()[0] if row.strip() else ''
        require(unit in own,'competing_service_active')
    for path in (PROOF,DROP_WS,DROP_ROT):
        require(not path.exists() and not path.is_symlink(),'prior_recovery_artifact_exists')
    raw=call('/usr/bin/journalctl','-u','cia-paper-research-d498.service',
             '--since','12 hours ago','-o','json','--no-pager',timeout=30)
    progress=provider_progress(raw,pwd.getpwnam(OWNER).pw_uid,now,boot)
    # Same-hour budget from the reviewed ranking implementation.
    sys.path.insert(0,str(REPO))
    from scripts.run_j1_auto_closed24h_rank_once import RECOVERY_LATEST_START_MS
    require(60_000<=now%3_600_000<=RECOVERY_LATEST_START_MS,'outside_recovery_window')
    return {'boot_ms':boot,'progress_ms':progress,'created_ms':now,'pointer':POINTER,'claim':CLAIM}


def verify_self(expected_sha):
    require(type(expected_sha) is str and re.fullmatch('[0-9a-f]{64}',expected_sha),
            'self_sha_required')
    script=Path(__file__).resolve(strict=True)
    script_stat=script.lstat()
    require(stat.S_ISREG(script_stat.st_mode) and script_stat.st_uid==0
            and script_stat.st_nlink==1 and not script_stat.st_mode&0o022
            and hashlib.sha256(script.read_bytes()).hexdigest()==expected_sha,
            'self_sha_mismatch')
    return script


def secure_parent(path):
    parent=path.parent.lstat()
    require(stat.S_ISDIR(parent.st_mode) and parent.st_uid==0
            and not parent.st_mode&0o022 and not path.parent.is_symlink(),
            'root_parent_unsafe')


def history_is_quiet():
    code=("import sys;sys.path.insert(0,sys.argv[1]);"
          "from scripts.run_j3_local_supervisor_d558 import history_lease;"
          "exec('with history_lease():\\n print(\\\"QUIET\\\")')")
    try:
        return call('/usr/sbin/runuser','-u',OWNER,'--',PY,'-I','-B','-c',code,
                    str(REPO),timeout=15)=='QUIET'
    except (OSError,subprocess.SubprocessError):
        return False


def apply(expected_sha):
    script=verify_self(expected_sha)
    proof=preflight()
    proof['code_sha256']=expected_sha
    supervisor_stopped=False
    n50_selected=False
    timers_attempted=False
    fallback_disable_attempted=False
    owner_attempted=False
    quiet_confirmed=True
    made=[]
    try:
        # The existing supervisor is already halted; stopping its timer only
        # prevents a tick from contending with this one-shot job. It remains
        # enabled on disk and is restored in finally or after a host reboot.
        sysctl('stop',SUP+'.timer');supervisor_stopped=True
        require(show(SUP+'.service','ActiveState') in ('inactive','failed'),
                'supervisor_started_during_isolation')
        secure_parent(PROOF)
        write_exclusive(PROOF,json.dumps(proof,sort_keys=True,separators=(',',':')).encode('ascii'))
        owner_attempted=True
        owner_completed=False
        try:
            try:
                raw=call('/usr/sbin/runuser','-u',OWNER,'--',PY,'-I','-B',
                         str(script),'owner',timeout=3450)
                owner_completed=True
            except subprocess.CalledProcessError as exc:
                # runuser waited for the owner program; its nonzero exit is
                # terminal, even though no capture success can be inferred.
                owner_completed=True
                try:
                    detail=json.loads(exc.stdout)
                    status=detail.get('status') if type(detail) is dict else None
                    if type(status) is not str or not re.fullmatch('[a-z0-9_]{1,100}',status):
                        status='owner_failure_unclassified'
                    reason=detail.get('reason') if type(detail) is dict else None
                    if reason is None and type(detail) is dict:
                        reason=detail.get('rank_failure_category')
                    if type(reason) is not str or not re.fullmatch('[A-Za-z0-9_]{1,100}',reason):
                        reason='not_reported'
                except (ValueError,TypeError):
                    status='owner_failure_unclassified'
                    reason='not_reported'
                raise Stop('owner_capture_failed_'+status+'_'+reason) from None
        finally:
            quiet_confirmed=owner_completed
            if not quiet_confirmed:
                for _ in range(5):
                    if history_is_quiet():
                        quiet_confirmed=True
                        break
                    time.sleep(1)
            if not quiet_confirmed:
                # Keep the existing timer enabled on disk so a host reboot
                # can recover it, but prevent a competing run in this boot.
                sysctl('stop',N2+'.timer')
                raise Stop('owner_lease_unconfirmed_fallback_stopped')
        result=json.loads(raw)
        require(result.get('status')=='n50_ws_epoch_rotation_complete'
                and result.get('new_epoch_activated') is True
                and result.get('prior_rotation_claim_preserved') is True
                and result.get('orders_sent') is False,'capture_not_confirmed')
        verify_reader_epoch(result)
        # Leave at least one minute before the existing 59:30 WS timer.
        require(time.time_ns()//1_000_000%3_600_000 < 3_510_000,
                'cutover_too_close_to_ws_timer')
        # Select the two v2 readers before starting their existing timers.
        for path,target in ((DROP_WS,READER),(DROP_ROT,REPO)):
            secure_parent(path)
            raw=('[Service]\nWorkingDirectory='+str(target)+'\n').encode('ascii')
            write_exclusive(path,raw);made.append((path,raw))
        sysctl('daemon-reload')
        for unit,target in ((WS+'.service',READER),(ROT+'.service',REPO)):
            require(show(unit,'WorkingDirectory')==str(target),'reader_selection_failed')
        call('/usr/bin/systemd-analyze','verify',WS+'.service',ROT+'.service',timeout=30)
        # N2 remains enabled until both WS timers are enabled. Their own
        # existing guard refuses work while N2 is enabled, so a crash in
        # this intermediate state does not run both collectors.
        timers_attempted=True
        sysctl('enable','--now',WS+'.timer',ROT+'.timer')
        require(all(show(x+'.timer','ActiveState')=='active' and
                    show(x+'.timer','UnitFileState')=='enabled' for x in (WS,ROT)),
                'n50_timers_unconfirmed')
        require(all(show(x+'.service','ActiveState') in ('inactive','failed')
                    and show(x+'.service','MainPID')=='0' for x in (WS,ROT)),
                'n50_started_before_cutover')
        fallback_disable_attempted=True
        sysctl('disable','--now',N2+'.timer')
        require(show(N2+'.timer','ActiveState')=='inactive'
                and show(N2+'.timer','UnitFileState')=='disabled', 'fallback_not_quiesced')
        # A stopped unit may retain an old systemd failure marker. The WS
        # preflight requires inactive, so clear only that marker after proving
        # the process is gone, then execute the exact installed guard.
        require(show(N2+'.service','MainPID')=='0'
                and show(N2+'.service','ActiveState') in ('inactive','failed'),
                'fallback_service_not_quiesced')
        sysctl('reset-failed',N2+'.service')
        code=("import sys;sys.path.insert(0,sys.argv[1]);"
              "from scripts.preflight_j1_n50_ws_systemd import main;"
              "sys.exit(main(['--require-old-collectors-quiesced']))")
        call('/usr/sbin/runuser','-u',OWNER,'--',PY,'-I','-B','-c',code,
             str(READER),timeout=30)
        n50_selected=True
        return result
    finally:
        try:
            if not n50_selected:
                # Keep fallback available even if a new epoch was sealed.
                if timers_attempted:
                    sysctl('disable','--now',ROT+'.timer',WS+'.timer')
                    sysctl('stop',ROT+'.service',WS+'.service')
                    require(all(show(x+'.service','ActiveState') in ('inactive','failed')
                                and show(x+'.service','MainPID')=='0' for x in (WS,ROT)),
                            'fallback_restore_collector_not_quiet')
                for path,raw in reversed(made):
                    require(path.is_file() and not path.is_symlink() and path.read_bytes()==raw,
                            'rollback_dropin_changed')
                    path.unlink()
                if made: sysctl('daemon-reload')
                if fallback_disable_attempted: sysctl('enable','--now',N2+'.timer')
        finally:
            if supervisor_stopped and (not owner_attempted or quiet_confirmed):
                sysctl('start',SUP+'.timer')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=('preflight','owner','apply'))
    parser.add_argument('--expected-sha256')
    args=parser.parse_args()
    try:
        if args.mode=='owner':
            result=owner_capture()
            print(json.dumps(result,sort_keys=True,separators=(',',':')))
            return 0 if result.get('status')=='n50_ws_epoch_rotation_complete' else 65
        if args.mode=='apply':
            def interrupted(signum,frame):
                raise Stop('interrupted')
            previous=signal.signal(signal.SIGTERM,interrupted)
            try: result=apply(args.expected_sha256)
            finally: signal.signal(signal.SIGTERM,previous)
            print(json.dumps({'status':'n50_selected_first_close_unverified',
                              'rank_network_requests':result.get('rank_network_requests'),
                              'orders_sent':False},sort_keys=True))
            return 0
        proof=preflight()
        print(json.dumps({'status':'preflight_only','progress_ms':proof['progress_ms'],
                          'network_requests':0,'orders_sent':False},sort_keys=True))
        return 0
    except Exception as e:
        print(json.dumps({'status':'not_confirmed','reason':str(e) if type(e) is Stop else type(e).__name__,
                          'orders_sent':False},sort_keys=True))
        return 65


if __name__=='__main__': raise SystemExit(main())
