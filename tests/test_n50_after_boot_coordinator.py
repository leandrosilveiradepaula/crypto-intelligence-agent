"""Offline proof, isolation, selection and fallback failure tests."""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

if os.name=='posix':
    spec=importlib.util.spec_from_file_location('after_boot',Path(__file__).resolve().parents[1]/
                                             'deploy/vps/recover_n50_after_boot_once.py')
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
else:
    m=None


@unittest.skipUnless(os.name=='posix', 'requires POSIX owner locks and systemd')
class CoordinatorTests(unittest.TestCase):
    def test_progress_requires_actual_post_boot_authenticated_public_get(self):
        boot=m.STARTED+10000;now=boot+30000
        event={'status':'d644_local_warmup_complete','snapshot_rest_gets':1,
               'historical_rest_symbols':1,'historical_rolled_symbols':49,'orders_sent':False}
        row={'_SYSTEMD_UNIT':'cia-paper-research-d498.service','_TRANSPORT':'stdout',
             '_UID':'999','MESSAGE':json.dumps(event),'__REALTIME_TIMESTAMP':str((boot+1)*1000)}
        self.assertEqual(m.provider_progress(json.dumps(row),999,now,boot),boot+1)
        for change in ({'_UID':'0'},{'_TRANSPORT':'journal'},
                       {'__REALTIME_TIMESTAMP':str((boot-1)*1000)},
                       {'MESSAGE':json.dumps({**event,'orders_sent':True})}):
            with self.assertRaises(m.Stop):
                m.provider_progress(json.dumps({**row,**change}),999,now,boot)

    def test_owner_failure_restores_supervisor_without_touching_fallback(self):
        with tempfile.TemporaryDirectory() as directory:
            proof=Path(directory)/'proof.json';commands=[]
            values={'boot_ms':1,'progress_ms':2,'created_ms':3,'pointer':'p','claim':'c'}
            def fail(*args,**kwargs):
                raise subprocess.CalledProcessError(65,args)
            with (patch.object(m,'verify_self',return_value=Path('/tmp/approved')),
                  patch.object(m,'preflight',return_value=values),
                  patch.object(m,'secure_parent'),patch.object(m,'PROOF',proof),
                  patch.object(m,'sysctl',side_effect=lambda *a:commands.append(a)),
                  patch.object(m,'show',return_value='inactive'),patch.object(m,'call',side_effect=fail),
                  patch.object(m,'history_is_quiet',return_value=True)):
                with self.assertRaisesRegex(m.Stop,'owner_capture_failed_'): m.apply('a'*64)
            self.assertEqual(commands,[('stop',m.SUP+'.timer'),('start',m.SUP+'.timer')])

    def test_cutover_failure_stops_new_collectors_before_restoring_n2(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);commands=[]
            proof=root/'proof';ws=root/'ws.conf';rot=root/'rot.conf'
            values={'boot_ms':1,'progress_ms':2,'created_ms':3,'pointer':'p','claim':'c'}
            def ctl(*args):
                commands.append(args)
                if args==('disable','--now',m.N2+'.timer'):
                    raise m.Stop('simulated_disable_failure')
            def show(unit,key):
                if key=='WorkingDirectory': return str(m.READER if unit==m.WS+'.service' else m.REPO)
                if key=='MainPID': return '0'
                if key=='UnitFileState': return 'enabled'
                if key=='ActiveState': return 'active' if unit.endswith('.timer') else 'inactive'
                raise AssertionError(key)
            result={'status':'n50_ws_epoch_rotation_complete','new_epoch_activated':True,
                    'prior_rotation_claim_preserved':True,'orders_sent':False}
            def call(*args,**kwargs):
                return json.dumps(result) if args[0]=='/usr/sbin/runuser' else ''
            with (patch.object(m,'verify_self',return_value=Path('/tmp/approved')),
                  patch.object(m,'preflight',return_value=values),patch.object(m,'secure_parent'),
                  patch.object(m,'PROOF',proof),patch.object(m,'DROP_WS',ws),patch.object(m,'DROP_ROT',rot),
                  patch.object(m,'sysctl',side_effect=ctl),patch.object(m,'show',side_effect=show),
                  patch.object(m.time,'time_ns',return_value=600_000_000_000),
                  patch.object(m,'call',side_effect=call),patch.object(m,'verify_reader_epoch'),
                  patch.object(m,'history_is_quiet',return_value=True)):
                with self.assertRaisesRegex(m.Stop,'simulated_disable_failure'):m.apply('a'*64)
            stop_at=commands.index(('stop',m.ROT+'.service',m.WS+'.service'))
            restore_at=commands.index(('enable','--now',m.N2+'.timer'))
            self.assertLess(stop_at,restore_at)
            self.assertEqual(commands[-1],('start',m.SUP+'.timer'))
            self.assertFalse(ws.exists());self.assertFalse(rot.exists())

    def test_success_enables_n50_before_disabling_fallback(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);commands=[]
            proof=root/'proof';ws=root/'ws.conf';rot=root/'rot.conf'
            values={'boot_ms':1,'progress_ms':2,'created_ms':3,'pointer':'p','claim':'c'}
            def show(unit,key):
                if key=='WorkingDirectory': return str(m.READER if unit==m.WS+'.service' else m.REPO)
                if key=='MainPID': return '0'
                if key=='UnitFileState': return 'disabled' if unit==m.N2+'.timer' else 'enabled'
                if key=='ActiveState': return 'active' if unit in (m.WS+'.timer',m.ROT+'.timer') else 'inactive'
                raise AssertionError(key)
            result={'status':'n50_ws_epoch_rotation_complete','new_epoch_activated':True,
                    'prior_rotation_claim_preserved':True,'orders_sent':False}
            def call(*args,**kwargs):
                return json.dumps(result) if args[0]=='/usr/sbin/runuser' else ''
            with (patch.object(m,'verify_self',return_value=Path('/tmp/approved')),
                  patch.object(m,'preflight',return_value=values),patch.object(m,'secure_parent'),
                  patch.object(m,'PROOF',proof),patch.object(m,'DROP_WS',ws),patch.object(m,'DROP_ROT',rot),
                  patch.object(m,'sysctl',side_effect=lambda *a:commands.append(a)),
                  patch.object(m,'show',side_effect=show),patch.object(m,'call',side_effect=call),
                  patch.object(m.time,'time_ns',return_value=600_000_000_000),
                  patch.object(m,'verify_reader_epoch')):
                self.assertEqual(m.apply('a'*64),result)
            self.assertLess(commands.index(('enable','--now',m.WS+'.timer',m.ROT+'.timer')),
                            commands.index(('disable','--now',m.N2+'.timer')))
            self.assertIn(('reset-failed',m.N2+'.service'),commands)
            self.assertEqual(commands[-1],('start',m.SUP+'.timer'))
            self.assertTrue(ws.exists() and rot.exists())

    def test_unconfirmed_owner_after_timeout_stops_fallback_and_supervisor(self):
        with tempfile.TemporaryDirectory() as directory:
            proof=Path(directory)/'proof';commands=[]
            values={'boot_ms':1,'progress_ms':2,'created_ms':3,'pointer':'p','claim':'c'}
            def timeout(*args,**kwargs):
                raise subprocess.TimeoutExpired(args,3450)
            with (patch.object(m,'verify_self',return_value=Path('/tmp/approved')),
                  patch.object(m,'preflight',return_value=values),patch.object(m,'secure_parent'),
                  patch.object(m,'PROOF',proof),patch.object(m,'sysctl',side_effect=lambda *a:commands.append(a)),
                  patch.object(m,'show',return_value='inactive'),patch.object(m,'call',side_effect=timeout),
                  patch.object(m,'history_is_quiet',return_value=False),patch.object(m.time,'sleep')):
                with self.assertRaisesRegex(m.Stop,'owner_lease_unconfirmed_fallback_stopped'):
                    m.apply('a'*64)
            self.assertIn(('stop',m.N2+'.timer'),commands)
            self.assertNotIn(('start',m.SUP+'.timer'),commands)
            self.assertNotIn(('enable','--now',m.N2+'.timer'),commands)

    def test_guard_failure_after_reset_restores_fallback(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);commands=[];calls=[]
            result={'status':'n50_ws_epoch_rotation_complete','new_epoch_activated':True,
                    'prior_rotation_claim_preserved':True,'orders_sent':False}
            def show(unit,key):
                if key=='WorkingDirectory': return str(m.READER if unit==m.WS+'.service' else m.REPO)
                if key=='MainPID': return '0'
                if key=='UnitFileState': return 'disabled' if unit==m.N2+'.timer' else 'enabled'
                if key=='ActiveState': return 'active' if unit in (m.WS+'.timer',m.ROT+'.timer') else 'inactive'
                raise AssertionError(key)
            def call(*args,**kwargs):
                if args[0]=='/usr/sbin/runuser':
                    calls.append(args)
                    if len(calls)==1: return json.dumps(result)
                    raise subprocess.CalledProcessError(65,args)
                return ''
            with (patch.object(m,'verify_self',return_value=Path('/tmp/approved')),
                  patch.object(m,'preflight',return_value={'created_ms':3}),
                  patch.object(m,'secure_parent'),patch.object(m,'PROOF',root/'proof'),
                  patch.object(m,'DROP_WS',root/'ws'),patch.object(m,'DROP_ROT',root/'rot'),
                  patch.object(m,'sysctl',side_effect=lambda *a:commands.append(a)),
                  patch.object(m,'show',side_effect=show),patch.object(m,'call',side_effect=call),
                  patch.object(m.time,'time_ns',return_value=600_000_000_000),
                  patch.object(m,'verify_reader_epoch')):
                with self.assertRaises(subprocess.CalledProcessError): m.apply('a'*64)
            self.assertIn(('reset-failed',m.N2+'.service'),commands)
            self.assertLess(commands.index(('stop',m.ROT+'.service',m.WS+'.service')),
                            commands.index(('enable','--now',m.N2+'.timer')))
            self.assertEqual(commands[-1],('start',m.SUP+'.timer'))


if __name__=='__main__': unittest.main()
