"""Additional fail-closed root/owner cutover tests for J1 D673, offline only."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch
import json
import os

SOURCE = Path(__file__).resolve().parents[1]/'deploy/vps/recover_j1_n50_d673_once.py'
spec=spec_from_file_location('cia_j1_d673_guards',SOURCE)
app=module_from_spec(spec)
spec.loader.exec_module(app)
TARGET=1797390000000
PIN='a'*40


def pretend_marker():
    return {'schema':'d673-one-shot','target_ms':TARGET,'expected_blob':PIN,
            'old_pointer_sha256':app.POINTER,'old_claim_sha256':app.ORIGINAL_CLAIM}


class RecoveryGuards(TestCase):
    def run_capture_case(self, *, quiet=True):
        calls=[]
        def owner(mode,*args,**kwargs):
            calls.append(mode)
            if mode=='_owner_probe':return 0,{'status':'owner_reviewed_candidate_validated_no_get'}
            if mode=='_owner_capture':raise app.Denied('simulated_uncertain_capture')
            if mode=='_owner_quiet':return 0,{'status':'history_lease_free_no_get' if quiet else 'lease_busy'}
            self.fail('unexpected owner mode')
        stat=SimpleNamespace(st_uid=0,st_mode=0o100600)
        with patch.object(app,'now_ms',return_value=TARGET+80000),\
             patch.dict(os.environ,{'INVOCATION_ID':'b'*32}),\
             patch.object(app,'prop',side_effect=lambda unit,key:'b'*32 if key=='InvocationID' else 'inactive'),\
             patch.object(app,'root_preflight'),\
             patch.object(app,'journal_proofs'),\
             patch.object(app,'competitors_empty',return_value=True),\
             patch.object(app,'owner',side_effect=owner),\
             patch.object(app,'system'),\
             patch.object(app,'restore_n2') as restore,\
             patch.object(app,'emit'),\
             patch.object(app.MARKER.__class__,'is_file',return_value=True),\
             patch.object(app.MARKER.__class__,'is_symlink',return_value=False),\
             patch.object(app.MARKER.__class__,'stat',return_value=stat),\
             patch.object(app.MARKER.__class__,'read_text',return_value=json.dumps(pretend_marker())):
            with self.assertRaisesRegex(app.Denied,'capture_unconfirmed_n2_safely_restored' if quiet else 'owner_lease_not_free'):
                app.execute(TARGET,PIN)
            self.assertEqual(calls.count('_owner_capture'),1)
            self.assertEqual(calls[-1],'_owner_quiet')
            self.assertEqual(restore.call_count,1 if quiet else 0)

    def test_uncertain_capture_restores_fallback_only_when_lease_free(self):
        self.run_capture_case(quiet=True)

    def test_occupied_lease_fails_closed_without_running_n2(self):
        self.run_capture_case(quiet=False)

    def test_cutover_imports_pinned_D605_even_under_python_I(self):
        states={app.N2+'.timer':'active',app.WS+'.timer':'inactive',app.ROT+'.timer':'inactive'}
        def prop(unit,key):
            if key=='ActiveState':return 'inactive' if unit.endswith('.service') else states[unit]
            if key=='UnitFileState':return 'enabled'
            return '0' if key=='MainPID' else ''
        def system(action,flag,unit):
            states[unit]='active' if action=='enable' else 'inactive'
        def call(*args,**kwargs):
            if 'runuser' in args[0]:
                self.assertIn('-I',args)
                self.assertIn('-c',args)
                self.assertNotIn('-m',args)
                code=args[args.index('-c')+1]
                self.assertIn(repr(str(app.D605)),code)
                return SimpleNamespace(stdout=json.dumps({'status':'old_collectors_quiesced_preflight_only',
                        'n2_quiesced':True,'orders_sent':False}),returncode=0)
            return SimpleNamespace(stdout='',returncode=0)
        with patch.object(app,'now_ms',return_value=TARGET+300000),\
             patch.object(app,'root_preflight'),\
             patch.object(app,'competitors_empty',return_value=True),\
             patch.object(app,'prop',side_effect=prop),\
             patch.object(app,'system',side_effect=system),\
             patch.object(app,'call',side_effect=call):
            app.cutover(PIN)
        self.assertEqual(states[app.WS+'.timer'],'active')
        self.assertEqual(states[app.ROT+'.timer'],'active')
        self.assertEqual(states[app.N2+'.timer'],'inactive')

    def test_cutover_validation_failure_rolls_back(self):
        def prop(unit,key):return 'inactive' if key=='ActiveState' else '0' if key=='MainPID' else 'disabled'
        def call(*args,**kwargs):
            if 'runuser' in args[0]:raise app.Denied('blocked_preflight')
            return SimpleNamespace(stdout='',returncode=0)
        with patch.object(app,'now_ms',return_value=TARGET+300000),\
             patch.object(app,'root_preflight'),\
             patch.object(app,'competitors_empty',return_value=True),\
             patch.object(app,'prop',side_effect=prop),\
             patch.object(app,'call',side_effect=call),\
             patch.object(app,'system') as ctl,\
             patch.object(app,'restore_n2') as restore:
            with self.assertRaisesRegex(app.Denied,'blocked_preflight'):
                app.cutover(PIN)
            self.assertEqual(restore.call_count,1)
            self.assertTrue(any(x.args==('disable','--now',app.WS+'.timer') for x in ctl.call_args_list))

    def test_source_excludes_live_order_and_unreviewed_claim_removal(self):
        text=SOURCE.read_text()
        for unexpected in ('place_order','create_order','/v5/order/create',
                           'unlink(','.unlink(', 'remove(', 'os.remove('):
            self.assertNotIn(unexpected,text)
        self.assertIn('reviewed_recovery_claim_sha256=ORIGINAL_CLAIM',text)
        self.assertIn('runner.history_lease()',text)
