#!/usr/bin/python3
"""Select pinned PAPER motor and backup, without restarting or scheduling."""
from __future__ import annotations
import base64
import argparse
from contextlib import ExitStack
from datetime import datetime,timezone
import hashlib
import json
import os
from pathlib import Path
import runpy
import time

HLP=Path('/opt/cia-paper-product/d663-motor-repo/deploy/vps/publish_d627_financial_once.py')
HLP_SHA='b7300ddce10d8b9a623093a7990bae603e07d84aa0a42feedb55eb3d3fb12b5e'
OLD_MOTOR=Path('/opt/cia-paper-product/d674-paper-mark-repo')
NEW_MOTOR=Path('/opt/cia-paper-product/d675-paper-mark-repo')
OLD_BACKUP=Path('/opt/cia-paper-recovery-d655/d674-mark-repo')
NEW_BACKUP=Path('/opt/cia-paper-recovery-d655/d675-mark-repo')
PANEL=Path('/opt/cia-paper-product/d667-panel-repo')
DROP=Path('/etc/systemd/system/cia-paper-research-d498.service.d/99-cia-zz-d627-financial.conf')
BACKUP_UNIT=Path('/etc/systemd/system/cia-paper-recovery-d655.service')
ACTIVATION=Path('/opt/cia-collection-supervisor/d624-funding-activation.json')
INTENT=Path('/var/lib/agente-financeiro-mcp-admin/cia-paper-mark-refresh-cutover-intent.json')
RECEIPT=Path('/var/lib/agente-financeiro-mcp-admin/cia-paper-mark-refresh-cutover-receipt.json')
HISTORY_LOCK=Path('/home/cia-probe/agent/d539-history.lock')
PROFILE_LOCK=Path('/home/cia-probe/agent/d487-profile-20261123/.paper-profile.lock')
PROFILE=Path('/home/cia-probe/agent/d487-profile-20261123/strategy.json')
OLD_MOTOR_PIN='e11c3df445357061b48ec99d96d42416d2ae4885'
OLD_MOTOR_TREE='74388092e5fc61c3672a65bb872ca246e120718b'
NEW_MOTOR_PIN='d8c6e01fcdee8351e4951b5a313730f2322fe793'
NEW_MOTOR_TREE='078f33071e052d94830d6aaca60aa086bb2d5c9f'
OLD_BACKUP_PIN='13217c3cff2674a36df1bfa4d298775c33b7fee7'
OLD_BACKUP_TREE='9c7b31e6a7258c43cf842c5c1c514b259637c6eb'
NEW_BACKUP_PIN='57f0650729a396b8e2fb9f996a215f09963323eb'
NEW_BACKUP_TREE='c9fc0734b48fca9ef95d5dbbf6830b994125f84e'
PANEL_PIN='50d6e0166aebc632c1487b68318b8e1e579c27d6'
PANEL_TREE='f828d2793711f1c9cd7f688ad5760e5d1d23dd97'
OLD_SHA={DROP:'7e4b14c6077cc0cfb57f3cf9588f21c1bc42ec9eda908ad14fdff5284f362c26',
         BACKUP_UNIT:'b312dece3a6b183e876b787d240afdb468239f0a402573e0d231a00aa3ab1d8a',
         ACTIVATION:'cd8de9d203d8f7a9a3952688206942126e979b0566ae4f934159b90065be1188'}
PRIOR_INTENT=Path('/opt/cia-paper-product/d663-cross-selection-intent.json')
PRIOR_INTENT_SHA='e2bd1f6cb5c2a6eaf77a83282330112dd7ea9e28740dd7b6ba329073d4c4f723'
UNITS=('cia-j1-rest-hourly.service','cia-j1-n50-ws.service',
       'cia-j1-n50-ws-rotate.service','cia-collection-supervisor.service',
       'cia-paper-recovery-d655.service')

class Stop(RuntimeError):pass
def require(ok, reason):
    if not ok:raise Stop(reason)
def owner_motor_identity(h):
    """Read the same process identity as the motor owner, without ptrace."""
    unit='cia-paper-research-d498.service'
    pid=h['show'](unit,'MainPID')
    start=h['show'](unit,'ExecMainStartTimestampMonotonic')
    require(h['show'](unit,'ActiveState')=='active' and pid.isdecimal()
            and int(pid)>0 and start.isdecimal() and int(start)>0,
            'motor_not_active')
    cwd=h['owner']('/usr/bin/readlink',f'/proc/{pid}/cwd',timeout=10).decode('ascii').strip()
    argv=h['owner']('/usr/bin/cat',f'/proc/{pid}/cmdline',timeout=10)
    require(cwd.startswith('/') and h['show'](unit,'MainPID')==pid
            and h['show'](unit,'ExecMainStartTimestampMonotonic')==start,
            'natural_rollover_during_check')
    return pid,start,Path(cwd),argv
def sha(raw):return hashlib.sha256(raw).hexdigest()
def replace_once(raw,old,new):
    require(raw.count(old)==1 and new not in raw,'unexpected_unit_content')
    return raw.replace(old,new)

def timers_ready(h):
    safe=True
    for timer in ('cia-paper-recovery-d655.timer','cia-j1-rest-hourly.timer'):
        require(h['show'](timer,'ActiveState')=='active' and h['show'](timer,'UnitFileState')=='enabled',
                'timer_state_changed')
        raw=h['show'](timer,'NextElapseUSecRealtime')
        deadline=datetime.strptime(raw,'%a %Y-%m-%d %H:%M:%S UTC').replace(tzinfo=timezone.utc).timestamp()
        remaining=deadline-time.time()
        require(remaining>120,'timer_too_close_for_preflight')
        safe=safe and remaining>300
    return safe

def units_quiet(h):
    for unit in UNITS:
        require(h['show'](unit,'ActiveState') in ('inactive','failed')
                and h['show'](unit,'MainPID')=='0'
                and h['show'](unit,'ControlPID')=='0','competing_service_active')

def build_changes(old):
    """Pin exact originals; change only the two paths and the executable pin."""
    require(set(old)==set(OLD_SHA),'unexpected_files')
    for path,want in OLD_SHA.items():require(sha(old[path])==want,'baseline_changed')
    backup=replace_once(old[BACKUP_UNIT],('WorkingDirectory='+str(OLD_BACKUP)+'\n').encode(),
                        ('WorkingDirectory='+str(NEW_BACKUP)+'\n').encode())
    drop=replace_once(old[DROP],('WorkingDirectory='+str(OLD_MOTOR)+'\n').encode(),
                      ('WorkingDirectory='+str(NEW_MOTOR)+'\n').encode())
    marker=json.loads(old[ACTIVATION]);canonical=lambda x:json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode('ascii')
    require(type(marker) is dict and marker.get('schema')=='d640-reviewed-rolling-funding-v3'
            and marker.get('motor_commit')==OLD_MOTOR_PIN and canonical(marker)==old[ACTIVATION],
            'activation_changed')
    marker['motor_commit']=NEW_MOTOR_PIN
    return {BACKUP_UNIT:backup,ACTIVATION:canonical(marker),DROP:drop}

def execute_transaction(h,old,new,old_identity,check_old_pair,check_selected):
    """Known bytes only. Restore originals if the original motor is still live."""
    order=(BACKUP_UNIT,ACTIVATION,DROP)
    try:
        require(h['motor_identity']()==old_identity,'motor_changed_before_selection')
        require(h['root_bytes'](BACKUP_UNIT)==old[BACKUP_UNIT],'backup_changed')
        h['atomic_file'](BACKUP_UNIT,new[BACKUP_UNIT],replace=True)
        h['cmd']('/usr/bin/systemd-analyze','verify',str(BACKUP_UNIT),timeout=45)
        h['cmd'](h['CTL'],'daemon-reload',timeout=45)
        check_old_pair()
        require(h['motor_identity']()==old_identity,'motor_changed_before_repin')
        for path in (ACTIVATION,DROP):
            require(h['root_bytes'](path)==old[path],'selection_conflict')
            h['atomic_file'](path,new[path],replace=True)
        h['cmd']('/usr/bin/systemd-analyze','verify',
                 'cia-paper-research-d498.service',str(BACKUP_UNIT),timeout=45)
        h['cmd'](h['CTL'],'daemon-reload',timeout=45)
        check_selected()
        return 'selected_pending_rollover'
    except BaseException:
        # Never alter the selection under a new running process. Leave the
        # durable intent for a carefully reviewed recovery instead.
        try:
            identity=h['motor_identity']()
            require(identity==old_identity,'motor_transition_requires_review')
            require(h['show']('cia-paper-recovery-d655.service','ActiveState')=='inactive',
                    'backup_started_requires_review')
            observed={path:h['root_bytes'](path) for path in order}
            require(all(observed[p] in (old[p],new[p]) for p in order),
                    'unknown_bytes_requires_review')
            for path in reversed(order):
                require(h['motor_identity']()==old_identity,'motor_transition_requires_review')
                require(h['root_bytes'](path)==observed[path],'selection_changed_during_rollback')
                if observed[path]==new[path]:h['atomic_file'](path,old[path],replace=True)
            h['cmd'](h['CTL'],'daemon-reload',timeout=45)
            require(all(h['root_bytes'](p)==old[p] for p in order),'rollback_unconfirmed')
        except BaseException:
            raise Stop('rollback_requires_owner_review') from None
        raise Stop('selection_rolled_back') from None

def main(mode='select', *, noninteractive_authorized=False):
    try:
        require(mode in ('preflight','select'),'invalid_mode')
        require(os.getuid()==os.geteuid()==0 and noninteractive_authorized is True,'root_and_explicit_authorization_required')
        require(not HLP.is_symlink() and HLP.is_file() and sha(HLP.read_bytes())==HLP_SHA,'helper_changed')
        h=runpy.run_path(str(HLP)); h['root_bytes'](HLP)
        h['motor_identity']=lambda: owner_motor_identity(h)
        require(sha(h['root_bytes'](h['SELECTOR']))==h['SELECTOR_SHA'],'selector_changed')
        require(not INTENT.exists() and not INTENT.is_symlink()
                and not RECEIPT.exists() and not RECEIPT.is_symlink(),'existing_intent_requires_review')
        for path,pin,tree in ((OLD_MOTOR,OLD_MOTOR_PIN,OLD_MOTOR_TREE),
                              (NEW_MOTOR,NEW_MOTOR_PIN,NEW_MOTOR_TREE),
                              (OLD_BACKUP,OLD_BACKUP_PIN,OLD_BACKUP_TREE),
                              (NEW_BACKUP,NEW_BACKUP_PIN,NEW_BACKUP_TREE),
                              (PANEL,PANEL_PIN,PANEL_TREE)):
            h['pin'](path,pin,tree)
        h['verify_tree_as_owner'](NEW_MOTOR,NEW_MOTOR_PIN,NEW_MOTOR_TREE)
        h['verify_tree_as_owner'](NEW_BACKUP,NEW_BACKUP_PIN,NEW_BACKUP_TREE)
        require(h['show']('cia-paper-config-d498.service','WorkingDirectory')==str(PANEL)
                and h['show']('cia-paper-config-d498.service','ActiveState')=='active',
                'panel_changed')
        require(h['show']('cia-paper-research-d498.service','WorkingDirectory')==str(OLD_MOTOR)
                and h['show']('cia-paper-recovery-d655.service','WorkingDirectory')==str(OLD_BACKUP),
                'unit_selection_changed')
        units_quiet(h)
        timers_ready(h)
        with ExitStack() as stack:
            for path in (HISTORY_LOCK,PROFILE_LOCK):stack.enter_context(h['existing_owner_lock'](path))
            old={p:h['root_bytes'](p) for p in OLD_SHA}
            new=build_changes(old)
            prior=h['root_bytes'](PRIOR_INTENT)
            require(sha(prior)==PRIOR_INTENT_SHA,'prior_intent_changed')
            prefix=json.loads(prior)['prefix']['prefix_cohorts']
            require(type(prefix) is int and prefix>=0,'prior_prefix_invalid')
            # D663's original NEW pin predates the already-selected D674
            # motor. Reuse every original check with the actual selected pin;
            # do not treat the previous D663 pin as the current runtime.
            preflight_code=("import json,sys; from scripts import preflight_cross_release_d663 as p; "
                "p.NEW=sys.argv[1]; "
                "print(json.dumps(p.check(selected=True,prefix_cohorts=int(sys.argv[2])),"
                "sort_keys=True,separators=(',',':')))")
            raw=h['owner'](h['VENV'],'-B','-c',preflight_code,OLD_MOTOR_PIN,str(prefix),
                    cwd=OLD_BACKUP,timeout=100)
            proof=json.loads(raw)
            require(proof.get('status')=='d663_cross_repin_preflight' and proof.get('runtime_verified') is True
                    and proof.get('read_only') is True and proof.get('state_file_unchanged') is True
                    and proof.get('public_gets')==0 and proof.get('orders_sent') is False,
                    'owner_preflight_failed')
            identity=h['motor_identity']()
            require(identity[2]==OLD_MOTOR and identity[3]==h['expected_argv'](
                    h['unit_args'](h['show']('cia-paper-research-d498.service','ExecStart'))),
                    'actual_motor_unverified')
            age_us=time.monotonic_ns()//1000-int(identity[1])
            lease_safe=0<=age_us<3_300_000_000
            units_quiet(h)
            timer_safe=timers_ready(h)
            if mode=='preflight':
                print('PAPER_PREFLIGHT=PASS\nSAFE_TO_SELECT='+('YES' if timer_safe and lease_safe else 'NO')+
                      '\nACTIVE_SERVICES_CHANGED=NO\nORDERS_SENT=NO')
                return 0
            require(timer_safe,'timer_too_close')
            require(lease_safe,'motor_lease_near_rollover')
            record={'schema':'paper-mark-cutover-v1','old':{str(p):base64.b64encode(v).decode('ascii') for p,v in old.items()},
                    'new_sha256':{str(p):sha(v) for p,v in new.items()},'old_pid':identity[0],
                    'old_start':identity[1],'orders_sent':False,'motor_restart_requested':False}
            h['atomic_file'](INTENT,h['canonical'](record))
            def old_pair():
                require(h['show']('cia-paper-recovery-d655.service','WorkingDirectory')==str(NEW_BACKUP),
                        'backup_reload_failed')
                code='import json;from scripts import create_paper_recovery_d655 as b;print(json.dumps(b.runtime_pair(b.sup.read_activation())))'
                pair=json.loads(h['owner'](h['VENV'],'-B','-c',code,cwd=NEW_BACKUP,timeout=35))
                require(pair==[OLD_MOTOR_PIN,PANEL_PIN],'old_pair_unverified')
            def selected():
                require(all(h['root_bytes'](p)==new[p] for p in old),'selection_readback_failed')
                require(h['show']('cia-paper-research-d498.service','WorkingDirectory')==str(NEW_MOTOR)
                        and h['show']('cia-paper-recovery-d655.service','WorkingDirectory')==str(NEW_BACKUP),
                        'unit_reload_failed')
                require(h['motor_identity']()==identity,'motor_transition_during_selection')
                owner_profile=h['owner']('/usr/bin/sha256sum',str(PROFILE),timeout=10).decode().split()[0]
                require(owner_profile==proof['profile_sha256'],'profile_changed')
            status=execute_transaction(h,old,new,identity,old_pair,selected)
            receipt={'schema':'paper-mark-selection-receipt-v1','status':status,
                     'motor_commit':NEW_MOTOR_PIN,'backup_commit':NEW_BACKUP_PIN,
                     'intent_sha256':sha(h['root_bytes'](INTENT)),
                     'motor_restart_requested':False,'orders_sent':False}
            h['atomic_file'](RECEIPT,h['canonical'](receipt))
        print('PAPER_SELECTION=PASS\nACTIVE_CODE=PENDING_NATURAL_ROLLOVER\n'
              'MOTOR_RESTART_REQUESTED=NO\nORDERS_SENT=NO')
        return 0
    except Stop as error:
        print('PAPER_SELECTION=NOT_CONFIRMED\nCATEGORY='+str(error)+'\nORDERS_SENT=NO')
        return 65
    except Exception as error:
        print('PAPER_SELECTION=NOT_CONFIRMED\nCATEGORY='+type(error).__name__+'\nORDERS_SENT=NO')
        return 65

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--preflight',action='store_true')
    group.add_argument('--select',action='store_true')
    parser.add_argument('--confirm-authorized-noninteractive', action='store_true')
    args=parser.parse_args()
    raise SystemExit(main('preflight' if args.preflight else 'select', noninteractive_authorized=args.confirm_authorized_noninteractive))
