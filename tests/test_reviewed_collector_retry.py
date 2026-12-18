"""Offline checks for an isolated, strictly evidenced collector retry."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from types import SimpleNamespace
from unittest import TestCase, skipUnless
from unittest.mock import MagicMock, patch
import json
import os
import tempfile

SOURCE=Path(__file__).resolve().parents[1]/'deploy/vps/reviewed_collector_retry.py'
spec=spec_from_file_location('reviewed_collector_retry',SOURCE)
app=module_from_spec(spec)
spec.loader.exec_module(app)
TARGET=3600000000
BLOB='a'*40
INVOCATION='b'*32


def fixture():
    core=SimpleNamespace(UNIT='fixture-collector',MARKER=Path('/fixture/marker'),
        BASE=Path('/fixture'),SELF=Path('/fixture/core'),POINTER='pointer',
        ORIGINAL_CLAIM='claim',HOUR=3600000,now_ms=lambda:TARGET+180000,
        in_window=lambda target,now: target+60000<=now<=target+112000)
    marker={'schema':'d673-one-shot','target_ms':TARGET,'expected_blob':BLOB,
            'old_pointer_sha256':core.POINTER,'old_claim_sha256':core.ORIGINAL_CLAIM}
    props={'InvocationID':INVOCATION,'ActiveState':'failed','Result':'exit-code',
           'ExecMainStatus':'65','ExecStart':
           'argv[]=/usr/bin/python3 -I -B '+str(core.SELF)+' _execute --target-ms '
           +str(TARGET)+' --expected-blob '+BLOB+' ;'}
    core.prop=lambda unit,key:props[key]
    row={'_SYSTEMD_UNIT':core.UNIT+'.service','_SYSTEMD_INVOCATION_ID':INVOCATION,
         '_TRANSPORT':'stdout','_UID':'0','__REALTIME_TIMESTAMP':str((TARGET+80000)*1000),
         'MESSAGE':json.dumps({'schema':'cia-j1-d673-reviewed-recovery-v1',
            'status':'not_confirmed','reason':'owner_run_or_output_failed','orders_sent':False})}
    return core,marker,props,row


@skipUnless(os.name=='posix', 'owner-only systemd retry')
class PriorEvidenceTests(TestCase):
    def run_proof(self, *, change_marker=None, change_props=None, change_rows=None,
                  uid=0, links=1):
        core,marker,props,row=fixture()
        if change_marker: marker.update(change_marker)
        if change_props: props.update(change_props)
        rows=[row] if change_rows is None else change_rows(row)
        core.call=lambda *a,**kw:SimpleNamespace(stdout='\n'.join(json.dumps(x) for x in rows))
        st=SimpleNamespace(st_uid=uid,st_nlink=links,st_mode=0o100600)
        with patch.object(Path,'is_file',return_value=True), \
             patch.object(Path,'is_symlink',return_value=False), \
             patch.object(Path,'stat',return_value=st), \
             patch.object(Path,'read_text',return_value=json.dumps(marker)):
            return app.prove_prior_failure(core)

    def test_exact_early_failure_passes(self):
        self.assertEqual(self.run_proof()['expected_blob'],BLOB)

    def test_normal_pam_logs_do_not_replace_application_evidence(self):
        def logs(row):
            pam={**row,'_TRANSPORT':'syslog','MESSAGE':'session opened'}
            return [pam,row]
        self.assertEqual(self.run_proof(change_rows=logs)['expected_blob'],BLOB)
        with self.assertRaises(app.Denied):
            self.run_proof(change_rows=lambda row:[{**row,'_TRANSPORT':'syslog'}])

    def test_wrong_marker_or_terminal_refused(self):
        for case in ({'change_marker':{'target_ms':TARGET+1}},
                     {'change_marker':{'old_claim_sha256':'changed'}},
                     {'change_props':{'ExecMainStatus':'0'}},
                     {'change_props':{'ExecStart':'unrelated'}},
                     {'change_props':{'InvocationID':'invalid'}},
                     {'uid':999},{'links':2}):
            with self.subTest(case=case),self.assertRaises(app.Denied):
                self.run_proof(**case)

    def test_extra_missing_or_mismatched_events_refused(self):
        def started(row):
            altered=json.loads(row['MESSAGE']);altered['status']='reviewed_recovery_started'
            return {**row,'MESSAGE':json.dumps(altered)}
        for change in (lambda row:[],lambda row:[started(row)],
                       lambda row:[row,started(row)],
                       lambda row:[{**row,'_UID':'999'}],
                       lambda row:[{**row,'_SYSTEMD_INVOCATION_ID':'c'*32}],
                       lambda row:[{**row,'__REALTIME_TIMESTAMP':str((TARGET+130000)*1000)}]):
            with self.subTest(change=change),self.assertRaises(app.Denied):
                self.run_proof(change_rows=change)

    def test_retry_marker_and_unit_are_distinct(self):
        core,_,_,_=fixture();old_unit,old_marker=core.UNIT,core.MARKER
        app.configure_retry(core)
        self.assertNotEqual(core.UNIT,old_unit)
        self.assertNotEqual(core.MARKER,old_marker)

    def test_source_pin_rejects_changed_bytes(self):
        st=SimpleNamespace(st_mode=0o100755,st_uid=0,st_nlink=1,st_size=4)
        path=Path('/fixture/source')
        with patch.object(Path,'resolve',return_value=path), \
             patch.object(Path,'lstat',return_value=st), \
             patch.object(Path,'read_bytes',return_value=b'test'):
            with self.assertRaisesRegex(app.Denied,'source_pin_mismatch'):
                app.verified_source(path,BLOB)

    def test_load_extensionless_source(self):
        with tempfile.TemporaryDirectory() as temporary:
            source=Path(temporary)/'collector'
            source.write_text('from pathlib import Path\nSELF=Path('+repr(str(source))+')\n')
            self.assertEqual(app.load_core(source).SELF,source)

    def test_main_refuses_before_arm_when_prior_proof_fails(self):
        with patch.object(app.os,'getuid',return_value=0), \
             patch.object(app.os,'geteuid',return_value=0), \
             patch.object(app.os,'umask'),patch.object(app,'verified_source'), \
             patch.object(app,'load_core',return_value=fixture()[0]), \
             patch.object(app,'add_owner_diagnostics'), \
             patch.object(app,'prove_prior_failure',side_effect=app.Denied('no proof')), \
             patch.object(app,'arm') as arm,patch('builtins.print'):
            result=app.main(['arm','--core','/fixture/core','--core-blob',BLOB,
                             '--self-blob',BLOB])
            self.assertEqual(result,65);arm.assert_not_called()

    def test_execute_rechecks_prior_and_reuses_core_with_separate_state(self):
        core,marker,_,_=fixture()
        core.execute=MagicMock()
        old_unit,old_marker=core.UNIT,core.MARKER
        with patch.object(app.os,'getuid',return_value=0), \
             patch.object(app.os,'geteuid',return_value=0), \
             patch.object(app.os,'umask'),patch.object(app,'verified_source'), \
             patch.object(app,'load_core',return_value=core), \
             patch.object(app,'add_owner_diagnostics'), \
             patch.object(app,'prove_prior_failure',return_value=marker) as proof:
            result=app.main(['execute','--core','/fixture/core','--core-blob',BLOB,
                             '--self-blob',BLOB,'--target-ms',str(TARGET)])
        self.assertEqual(result,0);proof.assert_called_once_with(core)
        core.execute.assert_called_once_with(TARGET,BLOB)
        self.assertNotEqual(core.UNIT,old_unit)
        self.assertNotEqual(core.MARKER,old_marker)

    def test_arm_is_one_shot_and_schedules_only_wrapper(self):
        core,_,_,_=fixture()
        with tempfile.TemporaryDirectory() as temporary:
            core.BASE=Path(temporary)
            app.configure_retry(core)
            core.root_preflight=MagicMock()
            core.journal_proofs=MagicMock()
            core.competitors_empty=lambda:True
            core.owner=MagicMock(return_value=(0,{'status':'owner_reviewed_candidate_validated_no_get'}))
            core.next_target=lambda now:TARGET+core.HOUR
            core.call=MagicMock()
            core.emit=MagicMock()
            core.prop=lambda unit,key: {'LoadState':'not-found','ActiveState':'active',
                                        'UnitFileState':'transient'}[key]
            with patch.object(app.sys.stdin,'isatty',return_value=True), \
                 patch.object(app.sys.stdout,'isatty',return_value=True):
                app.arm(core,core_path=Path('/fixture/core'),core_blob=BLOB,
                        self_path=Path('/fixture/wrapper'),self_blob=BLOB)
                with self.assertRaisesRegex(app.Denied,'retry_already_armed'):
                    app.arm(core,core_path=Path('/fixture/core'),core_blob=BLOB,
                            self_path=Path('/fixture/wrapper'),self_blob=BLOB)
            core.owner.assert_called_once_with('_owner_probe')
            self.assertEqual(core.call.call_count,1)
            command=core.call.call_args.args
            self.assertIn('/fixture/wrapper',command)
            self.assertIn('execute',command)
            self.assertNotIn('_owner_capture',command)
            saved=json.loads(core.MARKER.read_text())
            self.assertEqual(saved['expected_blob'],BLOB)
            self.assertEqual(saved['target_ms'],TARGET+core.HOUR)

    def test_owner_failure_diagnostic_does_not_change_result_or_leak_output(self):
        for reason,expected in (('BlockingIOError','BlockingIOError'),
                                ('private content','owner_probe_denied')):
            result=SimpleNamespace(returncode=65,stdout=json.dumps({'reason':reason}),stderr='secret')
            core=SimpleNamespace(call=MagicMock(return_value=result))
            app.add_owner_diagnostics(core)
            with self.subTest(reason=reason),patch('builtins.print') as printed:
                actual=core.call('/usr/sbin/runuser','_owner_probe',check=False)
                self.assertIs(actual,result)
                payload=json.loads(printed.call_args.args[0])
                self.assertEqual(payload['reason'],expected)
                self.assertNotIn('secret',json.dumps(payload))
