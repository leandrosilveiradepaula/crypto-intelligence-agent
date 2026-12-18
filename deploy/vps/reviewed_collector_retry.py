"""One reviewed retry after a collector exits before beginning capture.

The previously installed collector remains unchanged. All incident-specific
identities are read locally from its trusted module, marker and service journal.
There is no network access except whatever the existing collector itself permits.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from hashlib import sha1
import importlib.util
from importlib.machinery import SourceFileLoader
import json
import os
from pathlib import Path
import re
import stat
import sys


class Denied(RuntimeError):
    pass


def require(condition, reason):
    if not condition:
        raise Denied(reason)


def verified_source(path, expected):
    """Only import exact, root-owned regular files without writable links."""
    require(type(expected) is str and re.fullmatch('[0-9a-f]{40}',expected),
            'invalid_source_pin')
    require(path.is_absolute() and path.resolve(strict=True)==path,
            'unsafe_source_path')
    st=path.lstat()
    require(stat.S_ISREG(st.st_mode) and st.st_uid==0 and st.st_nlink==1
            and not(st.st_mode & 0o022) and st.st_size<=200000,
            'unsafe_source_file')
    payload=path.read_bytes()
    digest=sha1(b'blob '+str(len(payload)).encode('ascii')+b'\0'+payload).hexdigest()
    require(digest==expected,'source_pin_mismatch')


def load_core(path):
    loader=SourceFileLoader('reviewed_collector_core',str(path))
    spec=importlib.util.spec_from_loader(loader.name,loader)
    require(spec is not None and spec.loader is not None,'core_import_unavailable')
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    require(module.SELF==path,'core_path_mismatch')
    return module


def add_owner_diagnostics(core):
    """Expose only safe categories; never change the core's decision."""
    original=core.call
    allowed={'BlockingIOError','PermissionError','DataValidationError',
             'market_collection_guard_closed','owner_pointer_changed',
             'prior_reviewed_recovery_exists','original_claim_not_reviewable',
             'owner_identity_required'}
    def checked_call(*args,**kwargs):
        result=original(*args,**kwargs)
        if args and args[0]=='/usr/sbin/runuser' and '_owner_probe' in args:
            code=getattr(result,'returncode',None)
            if code!=0:
                reason='owner_process_error'
                output=getattr(result,'stdout','')
                if code==65 and type(output) is str and len(output)<=10000:
                    try: data=json.loads(output)
                    except ValueError: data={}
                    candidate=data.get('reason') if type(data) is dict else None
                    reason=candidate if type(candidate) is str and candidate in allowed else 'owner_probe_denied'
                print(json.dumps({'status':'owner_probe_diagnostic','reason':reason,
                                  'orders_sent':False},sort_keys=True),flush=True)
        return result
    core.call=checked_call


def prove_prior_failure(core):
    """Fail closed unless the prior invocation stopped before capture."""
    marker_path=core.MARKER
    require(marker_path.is_file() and not marker_path.is_symlink(),'prior_marker_missing')
    st=marker_path.stat()
    require(st.st_uid==0 and st.st_nlink==1 and stat.S_IMODE(st.st_mode)==0o600,
            'prior_marker_unsafe')
    marker=json.loads(marker_path.read_text(encoding='ascii'))
    require(type(marker) is dict and set(marker)=={
        'schema','target_ms','expected_blob','old_pointer_sha256','old_claim_sha256'},
        'prior_marker_invalid')
    target,blob=marker['target_ms'],marker['expected_blob']
    require(marker['schema']=='d673-one-shot' and type(target) is int
            and target>0 and target%core.HOUR==0 and target<core.now_ms()
            and type(blob) is str and re.fullmatch('[0-9a-f]{40}',blob)
            and marker['old_pointer_sha256']==core.POINTER
            and marker['old_claim_sha256']==core.ORIGINAL_CLAIM,'prior_marker_changed')
    unit=core.UNIT+'.service'
    invocation=core.prop(unit,'InvocationID')
    require(re.fullmatch('[0-9a-f]{32}',invocation or '') is not None
            and core.prop(unit,'ActiveState')=='failed'
            and core.prop(unit,'Result')=='exit-code'
            and core.prop(unit,'ExecMainStatus')=='65','prior_terminal_unverified')
    expected=('argv[]=/usr/bin/python3 -I -B '+str(core.SELF)+' _execute '
              '--target-ms '+str(target)+' --expected-blob '+blob+' ;')
    require(expected in core.prop(unit,'ExecStart'),'prior_command_mismatch')
    z=core.call('/usr/bin/journalctl','--no-pager','-o','json',
                '_SYSTEMD_UNIT='+unit,'_SYSTEMD_INVOCATION_ID='+invocation,timeout=20)
    require(0<len(z.stdout)<=250000,'prior_journal_unavailable')
    events=[]
    for line in z.stdout.splitlines():
        row=json.loads(line)
        require(type(row) is dict and row.get('_SYSTEMD_UNIT')==unit
                and row.get('_SYSTEMD_INVOCATION_ID')==invocation,
                'prior_journal_origin_invalid')
        if row.get('_TRANSPORT')!='stdout': continue
        require(row.get('_UID')=='0','prior_journal_origin_invalid')
        timestamp=int(row['__REALTIME_TIMESTAMP'])//1000
        require(core.in_window(target,timestamp),'prior_journal_time_invalid')
        events.append(json.loads(row['MESSAGE']))
    require(events==[{'schema':'cia-j1-d673-reviewed-recovery-v1',
                      'status':'not_confirmed','reason':'owner_run_or_output_failed',
                      'orders_sent':False}], 'prior_capture_not_excluded')
    return marker


def configure_retry(core):
    core.UNIT=core.UNIT+'-retry'
    core.MARKER=core.BASE/(core.UNIT+'.json')


def arm(core, *, core_path, core_blob, self_path, self_blob):
    require(sys.stdin.isatty() and sys.stdout.isatty(),'local_root_tty_required')
    core.root_preflight(core_blob)
    core.journal_proofs()
    require(core.competitors_empty(),'active_collector')
    require(core.prop(core.UNIT+'.timer','LoadState')=='not-found'
            and core.prop(core.UNIT+'.service','LoadState')=='not-found',
            'retry_unit_already_exists')
    require(not core.MARKER.exists() and not core.MARKER.is_symlink(),
            'retry_already_armed_or_attempted')
    _,proof=core.owner('_owner_probe')
    require(proof.get('status')=='owner_reviewed_candidate_validated_no_get',
            'owner_claim_or_market_guard_not_ready')
    target=core.next_target(core.now_ms())
    event=datetime.fromtimestamp((target+80000)/1000,timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')
    fd=os.open(core.MARKER,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,'w',encoding='ascii') as out:
        json.dump({'schema':'d673-one-shot','target_ms':target,'expected_blob':core_blob,
                   'old_pointer_sha256':core.POINTER,'old_claim_sha256':core.ORIGINAL_CLAIM},
                  out,sort_keys=True)
        out.flush();os.fsync(out.fileno())
    dfd=os.open(core.BASE,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(dfd)
    finally:os.close(dfd)
    core.call('/usr/bin/systemd-run','--unit='+core.UNIT,'--on-calendar='+event,
              '--timer-property=AccuracySec=1s','--timer-property=RandomizedDelaySec=0',
              '--timer-property=Persistent=no','--property=Type=oneshot',
              '--property=TimeoutStartSec=1800','--property=KillMode=control-group',
              '--property=NoNewPrivileges=yes','/usr/bin/python3','-I','-B',str(self_path),
              'execute','--core',str(core_path),'--core-blob',core_blob,
              '--self-blob',self_blob,'--target-ms',str(target),timeout=25)
    require(core.prop(core.UNIT+'.timer','ActiveState')=='active'
            and core.prop(core.UNIT+'.timer','UnitFileState') in ('transient','static'),
            'retry_timer_unconfirmed')
    core.emit('reviewed_retry_armed',calendar_utc=event,network_requests=0,
              capture_executed=False,original_marker_preserved=True)


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=('arm','execute'))
    parser.add_argument('--core',required=True,type=Path)
    parser.add_argument('--core-blob',required=True)
    parser.add_argument('--self-blob',required=True)
    parser.add_argument('--target-ms',type=int)
    args=parser.parse_args(argv)
    try:
        require(os.getuid()==os.geteuid()==0,'root_required')
        os.umask(0o077)
        self_path=Path(__file__).absolute()
        verified_source(self_path,args.self_blob)
        verified_source(args.core,args.core_blob)
        core=load_core(args.core)
        add_owner_diagnostics(core)
        prior=prove_prior_failure(core)
        require(prior['expected_blob']==args.core_blob,'prior_core_pin_changed')
        configure_retry(core)
        if args.mode=='arm':
            require(args.target_ms is None,'no_target_on_arm')
            arm(core,core_path=args.core,core_blob=args.core_blob,
                self_path=self_path,self_blob=args.self_blob)
        else:
            require(type(args.target_ms) is int,'target_required')
            core.execute(args.target_ms,args.core_blob)
        return 0
    except Exception as exc:
        print(json.dumps({'status':'not_confirmed',
                          'reason':str(exc) if type(exc) is Denied else type(exc).__name__,
                          'orders_sent':False},sort_keys=True),flush=True)
        return 65


if __name__=='__main__':
    raise SystemExit(main())
