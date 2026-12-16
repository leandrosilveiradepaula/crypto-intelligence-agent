"""Offline safety tests for the reviewed, one-shot N50 recovery gate."""
from __future__ import annotations

from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

SOURCE = Path(__file__).resolve().parents[1] / 'deploy' / 'vps' / 'recover_j1_n50_d673_once.py'
SPEC = spec_from_file_location('recover_n50_d673_test', SOURCE)
app = module_from_spec(SPEC)
SPEC.loader.exec_module(app)


class RecoverySafetyTests(unittest.TestCase):
    def test_next_target_is_future_and_hourly(self):
        for offset in (0, 1, 60000, 80000, 119999, 3599999):
            stamp = 1797386400000 + offset
            target = app.next_target(stamp)
            self.assertEqual(target, 1797390000000)
            self.assertGreater(target, stamp)

    def test_invalid_target_input_denied(self):
        for value in (None, False, 0, -1, 1.25, '1797386400000'):
            with self.assertRaises(app.Denied):
                app.next_target(value)

    def test_capture_requires_exact_causal_window(self):
        t = 1797390000000
        for ms in (60000, 80000, 112000):
            self.assertTrue(app.in_window(t, t+ms))
        for ms in (-1, 0, 59999, 112001, 120000, 3600000):
            self.assertFalse(app.in_window(t, t+ms))
        for bad in (None, False, 0, t+1, 3.4):
            self.assertFalse(app.in_window(bad, t+80000))

    def test_original_and_postfailure_evidence_both_required(self):
        original = {
            'status':'n50_ws_rotation_rank_abstain_no_retry',
            'attempt_claimed':True, 'rank_network_requests':4,
            'new_epoch_activated':False,'old_epoch_preserved':True,
            'orders_sent':False,
        }
        health = {
            'status':'d644_local_warmup_complete',
            'snapshot_rest_gets':1, 'historical_rest_symbols':1,
            'orders_sent':False,
        }
        def fixture(orig=True, good=True):
            rank = [
                {'__REALTIME_TIMESTAMP':str(1796850084125*1000),
                 'MESSAGE':json.dumps(original if orig else {**original,'rank_network_requests':5})},
                {'__REALTIME_TIMESTAMP':str(app.ORIGINAL_TERMINAL*1000),
                 'MESSAGE':'cia-j1-n50-ws-rotate.service: Failed with result \'exit-code\'.'},
            ]
            paper=[{'__REALTIME_TIMESTAMP':str(app.POST_FAILURE_PROGRESS*1000),
                    'MESSAGE':json.dumps(health if good else {**health,'snapshot_rest_gets':0})}]
            return [SimpleNamespace(stdout='\n'.join(json.dumps(x) for x in data),returncode=0)
                    for data in (rank,paper)]
        for orig,good,expected in ((True,True,True),(False,True,False),(True,False,False)):
            with self.subTest(original_valid=orig,provider_progress=good):
                with patch.object(app,'call',side_effect=fixture(orig,good)):
                    if expected:
                        app.journal_proofs()
                    else:
                        with self.assertRaises(app.Denied):
                            app.journal_proofs()

    def test_arm_without_tty_never_uses_root_or_network(self):
        with patch.object(app.sys,'stdin',SimpleNamespace(isatty=lambda:False)),\
             patch.object(app,'root_preflight') as guarded:
            with self.assertRaises(app.Denied):
                app.arm('a'*40)
            guarded.assert_not_called()

    def test_execute_wrong_time_does_not_touch_services(self):
        with patch.object(app,'now_ms',return_value=1797390000000),\
             patch.object(app,'system') as sc:
            with self.assertRaises(app.Denied):
                app.execute(1797390000000,'a'*40)
            sc.assert_not_called()

    def test_owner_output_must_explicitly_deny_live_orders(self):
        bad=SimpleNamespace(stdout='{"status":"ok","orders_sent":true}',returncode=0)
        with patch.object(app,'call',return_value=bad):
            with self.assertRaises(app.Denied):
                app.owner('_owner_probe')

    def test_d594_repo_component_sha_is_40_hex_and_verified_exactly(self):
        # Original D673 incorrectly embedded a 39-character SHA and denied
        # a pristine checkout with misleading repo_component_changed.
        expected = 'ab54df1d55c5eb9a9597326d8b1cd59df70c3793'
        self.assertEqual(app.D594_ROTATE_BLOB, expected)
        for value in (app.D594_PIN, app.D594_ROTATE_BLOB, app.D605_PIN):
            self.assertIsNotNone(app.SHA40.fullmatch(value))
        for digest in (app.POINTER, app.ORIGINAL_CLAIM):
            self.assertRegex(digest, r'\A[0-9a-f]{64}\Z')

    def test_short_component_pin_fails_before_git_or_other_mutation(self):
        from unittest.mock import patch
        with patch.object(app, 'call') as command:
            with self.assertRaisesRegex(app.Denied, 'repo_component_pin_invalid'):
                app.repo_verified(app.D594, app.D594_PIN,
                                  'scripts/rotate_j1_n50_ws_epoch_once.py',
                                  app.D594_ROTATE_BLOB[:-1])
            command.assert_not_called()

    def test_import_is_pure_and_terminal_version_is_bound(self):
        self.assertEqual(app.ORIGINAL_CLAIM, 'e70b773df6ab62c5bc960e8713abbcfd60550fb16ec4cb88cd81dad0dd827d0c')
        self.assertGreater(app.POST_FAILURE_PROGRESS,app.ORIGINAL_TERMINAL)
        self.assertLess(app.ORIGINAL_STARTED,app.ORIGINAL_TERMINAL)
        self.assertEqual(app.D605_PIN,'6444567e3e0e4fa82c4f8c0f05d0d429703171c4')

if __name__ == '__main__':
    unittest.main()
