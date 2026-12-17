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
        now=app.POST_FAILURE_PROGRESS + 2*app.HOUR
        def fixture(orig=True, good=True, recent=True):
            rank=[
                {'__REALTIME_TIMESTAMP':str(1796850084125*1000),
                 'MESSAGE':json.dumps(original if orig else {**original,'rank_network_requests':5})},
                {'__REALTIME_TIMESTAMP':str(app.ORIGINAL_TERMINAL*1000),
                 'MESSAGE':"cia-j1-n50-ws-rotate.service: Failed with result 'exit-code'."},
            ]
            old=[{'__REALTIME_TIMESTAMP':str(app.POST_FAILURE_PROGRESS*1000),
                  'MESSAGE':json.dumps(health if good else {**health,'snapshot_rest_gets':0})}]
            fresh=[{'__REALTIME_TIMESTAMP':str((now-5000)*1000),
                    '_SYSTEMD_UNIT':'cia-paper-research-d498.service',
                    '_TRANSPORT':'stdout','_UID':'999',
                    'MESSAGE':json.dumps({**health,'historical_rolled_symbols':49,
                                          'snapshot_rest_gets':1 if recent else 0})}]
            return [SimpleNamespace(stdout='\n'.join(json.dumps(x) for x in data),returncode=0)
                    for data in (rank,old,fresh)]
        for orig,good,recent,expected in ((True,True,True,True),
                                          (False,True,True,False),
                                          (True,False,True,False),
                                          (True,True,False,False)):
            with self.subTest(original_valid=orig,provider_progress=good,recent=recent):
                with patch.object(app,'call',side_effect=fixture(orig,good,recent)),\
                     patch.object(app,'owner_uid',return_value=999),\
                     patch.object(app,'now_ms',return_value=now):
                    if expected:
                        self.assertEqual(app.journal_proofs(),now-5000)
                    else:
                        with self.assertRaises(app.Denied):
                            app.journal_proofs()


    def test_original_boot_archive_never_fabricates_terminal(self):
        good=('IDX BOOT ID                          FIRST ENTRY                 LAST ENTRY\n'
              '  0 9f04225013ae4c839d208e2e26050bc9 Fri 2026-12-11 01:44:51 UTC '
              'Thu 2026-12-17 19:00:22 UTC\n')
        self.assertTrue(app.original_log_archived(good))
        for txt in ('',good.replace('2026-12-11','2026-12-09'),
                    good.replace('9f04225013ae4c839d208e2e26050bc9','invalid-boot'),
                    good.replace('2026-12-11','2030-12-11')):
            with self.subTest(input=txt[:35]):
                if txt=='' or 'invalid-boot' in txt:
                    with self.assertRaises(app.Denied):
                        app.original_log_archived(txt)
                else:
                    self.assertFalse(app.original_log_archived(txt))

    def test_journal_expired_original_requires_valid_boot_retention_and_recent_get(self):
        old={'status':'d644_local_warmup_complete','snapshot_rest_gets':1,
             'historical_rest_symbols':1,'orders_sent':False}
        now=app.POST_FAILURE_PROGRESS+app.HOUR
        boot=('IDX BOOT ID                          FIRST ENTRY                 LAST ENTRY\n'
              '  0 9f04225013ae4c839d208e2e26050bc9 Fri 2026-12-11 01:44:51 UTC '
              'Thu 2026-12-17 19:00:22 UTC\n')
        ancient=[{'__REALTIME_TIMESTAMP':str(app.POST_FAILURE_PROGRESS*1000),
                  'MESSAGE':json.dumps(old)}]
        fresh=[{'__REALTIME_TIMESTAMP':str((now-1000)*1000),
                '_SYSTEMD_UNIT':'cia-paper-research-d498.service',
                '_TRANSPORT':'stdout','_UID':'999',
                'MESSAGE':json.dumps({**old,'historical_rolled_symbols':49})}]
        def fake(boot_data):
            groups=[[],ancient,fresh]
            # Journal call order: old rotation, list-boots, old PAPER, recent PAPER.
            return [
                SimpleNamespace(stdout='',returncode=0),
                SimpleNamespace(stdout=boot_data,returncode=0),
                SimpleNamespace(stdout='\n'.join(json.dumps(x) for x in ancient),
                                returncode=0),
                SimpleNamespace(stdout='\n'.join(json.dumps(x) for x in fresh),
                                returncode=0),
            ]
        for data,valid in ((boot,True),(boot.replace('2026-12-11','2026-12-09'),False)):
            with patch.object(app,'call',side_effect=fake(data)), \
                 patch.object(app,'owner_uid',return_value=999), \
                 patch.object(app,'now_ms',return_value=now):
                if valid:
                    self.assertEqual(app.journal_proofs(),now-1000)
                else:
                    with self.assertRaisesRegex(app.Denied,'original_rotation_terminal_not_proven'):
                        app.journal_proofs()

    def test_both_old_events_archived_require_new_authenticated_paper_evidence(self):
        old={'status':'d644_local_warmup_complete','snapshot_rest_gets':1,
             'historical_rest_symbols':1,'orders_sent':False}
        now=app.POST_FAILURE_PROGRESS+30*app.HOUR
        boot=('IDX BOOT ID                          FIRST ENTRY                 LAST ENTRY\n'
              '  0 9f04225013ae4c839d208e2e26050bc9 Thu 2026-12-17 04:00:00 UTC '
              'Thu 2026-12-17 07:00:22 UTC\n')
        fresh=[{'__REALTIME_TIMESTAMP':str((now-5000)*1000),
                '_SYSTEMD_UNIT':'cia-paper-research-d498.service',
                '_TRANSPORT':'stdout','_UID':'999',
                'MESSAGE':json.dumps({**old,'historical_rolled_symbols':49})}]
        def outputs(boot_data, valid_recent=True, partial_old=False):
            old_rows=([{'__REALTIME_TIMESTAMP':str(app.POST_FAILURE_PROGRESS*1000),
                        'MESSAGE':json.dumps({**old,'snapshot_rest_gets':0})}]
                     if partial_old else [])
            fresh_rows=(fresh if valid_recent else [])
            return [
                SimpleNamespace(stdout='',returncode=0),
                SimpleNamespace(stdout=boot_data,returncode=0),
                SimpleNamespace(stdout='\n'.join(json.dumps(x) for x in old_rows),
                                returncode=0),
                SimpleNamespace(stdout='\n'.join(json.dumps(x) for x in fresh_rows),
                                returncode=0),
            ]
        for valid_recent,partial_old,expected in ((True,False,True),
                                                   (False,False,False),
                                                   (True,True,False)):
            with self.subTest(valid_recent=valid_recent,partial_old=partial_old):
                with patch.object(app,'call',side_effect=outputs(boot,valid_recent,partial_old)), \
                     patch.object(app,'owner_uid',return_value=999), \
                     patch.object(app,'now_ms',return_value=now):
                    if expected:
                        self.assertEqual(app.journal_proofs(),now-5000)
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

    def test_reviewed_history_guard_uses_exact_d592_receipt_and_real_rest_gate(self):
        from types import ModuleType
        from unittest.mock import MagicMock, patch
        import sys

        mod=ModuleType('crypto_intelligence_agent.j3_independent_mark_d592')
        prior=SimpleNamespace(mode='halted',reason='no_progress')
        eligible=SimpleNamespace(mode='ready',reason='batch_progress')
        review=object()
        mod.read_review=MagicMock(return_value=review)
        mod.effective_state=MagicMock(return_value=eligible)
        runner=SimpleNamespace(STATE=object(),read_state=MagicMock(return_value=prior),
                               rest_allowed=MagicMock(side_effect=lambda st, now: st is eligible))
        with patch.dict(sys.modules, {'crypto_intelligence_agent.j3_independent_mark_d592':mod}):
            self.assertTrue(app.reviewed_history_guard(runner,1234567))
        mod.read_review.assert_called_once_with(runner.STATE, prior)
        mod.effective_state.assert_called_once_with(review, prior)
        runner.rest_allowed.assert_called_once_with(eligible,1234567)

    def test_reviewed_history_guard_fails_closed_for_unreviewed_or_blocked_state(self):
        from types import ModuleType
        from unittest.mock import MagicMock, patch
        import sys
        mod=ModuleType('crypto_intelligence_agent.j3_independent_mark_d592')
        mod.read_review=MagicMock(return_value=None)
        mod.effective_state=MagicMock()
        halted=SimpleNamespace(mode='halted',reason='rate_limit_no_progress')
        runner=SimpleNamespace(STATE=object(),read_state=lambda:halted,
                               rest_allowed=MagicMock(return_value=True))
        with patch.dict(sys.modules, {'crypto_intelligence_agent.j3_independent_mark_d592':mod}):
            self.assertFalse(app.reviewed_history_guard(runner,42))
            mod.effective_state.assert_not_called()
            runner.rest_allowed.assert_not_called()
            ready=SimpleNamespace(mode='ready',reason='initialized')
            runner.read_state=lambda:ready
            runner.rest_allowed.return_value=False
            self.assertFalse(app.reviewed_history_guard(runner,42))
            runner.rest_allowed.assert_called_once_with(ready,42)

    def test_reviewed_history_guard_propagates_invalid_receipt(self):
        from types import ModuleType
        from unittest.mock import MagicMock, patch
        import sys
        mod=ModuleType('crypto_intelligence_agent.j3_independent_mark_d592')
        mod.read_review=MagicMock(side_effect=ValueError('invalid review'))
        mod.effective_state=MagicMock()
        runner=SimpleNamespace(STATE=object(),read_state=lambda:object(),
                               rest_allowed=MagicMock(return_value=True))
        with patch.dict(sys.modules, {'crypto_intelligence_agent.j3_independent_mark_d592':mod}):
            with self.assertRaisesRegex(ValueError, 'invalid review'):
                app.reviewed_history_guard(runner,42)
        runner.rest_allowed.assert_not_called()

    def test_historical_terminal_no_progress_is_scoped_not_global_market_halt(self):
        from types import ModuleType
        from unittest.mock import MagicMock, patch
        import sys
        mod=ModuleType('crypto_intelligence_agent.j3_independent_mark_d592')
        mod.read_review=MagicMock(return_value=None)
        mod.effective_state=MagicMock()
        observed=SimpleNamespace(
            mode='halted',reason='no_progress',block_rest=False,
            updated_ms=1796530000000,not_before_ms=1796536131278,
            coverage=SimpleNamespace(trade_expected=5245798,trade_saved=5245706,
                mark_expected=5587323,mark_saved=5584323,mark_gaps=0))
        permitted=MagicMock(return_value=True)
        runner=SimpleNamespace(STATE=object(),read_state=lambda:observed,
                               rest_allowed=permitted)
        t=app.POST_FAILURE_PROGRESS + 6*app.HOUR
        with patch.dict(sys.modules, {'crypto_intelligence_agent.j3_independent_mark_d592':mod}):
            self.assertTrue(app.reviewed_history_guard(runner,t))
        self.assertEqual(observed.mode,'halted')
        self.assertEqual(observed.coverage.mark_saved,5584323)
        mod.effective_state.assert_not_called()
        permitted.assert_called_once_with(observed,t)

    def test_historical_exception_never_overrides_provider_pause_busy_or_missing_proof(self):
        from types import ModuleType
        from unittest.mock import MagicMock,patch
        import sys
        mod=ModuleType('crypto_intelligence_agent.j3_independent_mark_d592')
        mod.read_review=MagicMock(return_value=None)
        mod.effective_state=MagicMock()
        t=app.POST_FAILURE_PROGRESS+app.HOUR
        base=dict(mode='halted',reason='no_progress',block_rest=False,
                  updated_ms=app.POST_FAILURE_PROGRESS-300000,
                  not_before_ms=app.POST_FAILURE_PROGRESS-60000,
                  coverage=SimpleNamespace(trade_expected=100,trade_saved=92,
                      mark_expected=200,mark_saved=199,mark_gaps=0))
        fake=SimpleNamespace(**base)
        runner=SimpleNamespace(STATE=object(),read_state=lambda:fake,
                               rest_allowed=MagicMock(return_value=True))
        with patch.dict(sys.modules,{'crypto_intelligence_agent.j3_independent_mark_d592':mod}):
            for patchValues in ({'reason':'rate_limit_no_progress'},
                                {'reason':'unclassified_failure'},
                                {'block_rest':True},
                                {'mode':'inflight'},
                                {'not_before_ms':t+300000},
                                {'updated_ms':t+1},
                                {'coverage':SimpleNamespace(trade_expected=100,trade_saved=92,
                                   mark_expected=200,mark_saved=199,mark_gaps=1)}):
                runner.read_state=lambda d=patchValues: SimpleNamespace(**(base|d))
                runner.rest_allowed.reset_mock()
                self.assertFalse(app.reviewed_history_guard(runner,t))
                runner.rest_allowed.assert_not_called()
            runner.read_state=lambda:fake
            self.assertFalse(app.reviewed_history_guard(runner,app.POST_FAILURE_PROGRESS-1))
            # Age is root-validated using authenticated fresh journald,
            # not an unrelated fixed deadline on an old historical receipt.
            self.assertTrue(app.reviewed_history_guard(runner,
                app.POST_FAILURE_PROGRESS+24*app.HOUR+1))
            runner.rest_allowed.return_value=False
            self.assertFalse(app.reviewed_history_guard(runner,t))
        self.assertEqual(fake.mode,'halted')

    def test_invalid_d592_review_does_not_get_historical_exception(self):
        from types import ModuleType
        from unittest.mock import MagicMock,patch
        import sys
        mod=ModuleType('crypto_intelligence_agent.j3_independent_mark_d592')
        mod.read_review=MagicMock(side_effect=ValueError('bad-signed-review'))
        mod.effective_state=MagicMock()
        x=SimpleNamespace(mode='halted',reason='no_progress')
        runner=SimpleNamespace(STATE=object(),read_state=lambda:x,
                               rest_allowed=MagicMock(return_value=True))
        with patch.dict(sys.modules,{'crypto_intelligence_agent.j3_independent_mark_d592':mod}):
            with self.assertRaisesRegex(ValueError,'bad-signed-review'):
                app.reviewed_history_guard(runner,app.POST_FAILURE_PROGRESS+app.HOUR)
        runner.rest_allowed.assert_not_called()

    def test_recent_progress_requires_source_uid_unit_and_bounded_time(self):
        import copy
        now=app.POST_FAILURE_PROGRESS + 30*app.HOUR
        event={'__REALTIME_TIMESTAMP':str((now-9000)*1000),
               '_SYSTEMD_UNIT':'cia-paper-research-d498.service',
               '_TRANSPORT':'stdout','_UID':'999',
               'MESSAGE':json.dumps({'status':'d644_local_warmup_complete',
                   'orders_sent':False,'snapshot_rest_gets':12,
                   'historical_rest_symbols':15,'historical_rolled_symbols':35})}
        self.assertEqual(app.recent_public_progress([event],now,999),now-9000)
        for updates in ({'_UID':'0'},{'_TRANSPORT':'syslog'},
                        {'_SYSTEMD_UNIT':'other.service'},
                        {'__REALTIME_TIMESTAMP':str((now-13*app.HOUR)*1000)},
                        {'__REALTIME_TIMESTAMP':str((now+1000)*1000)}):
            with self.subTest(updates=updates):
                corrupted={**event,**updates}
                with self.assertRaisesRegex(app.Denied,'recent_public_progress_not_proven'):
                    app.recent_public_progress([corrupted],now,999)
        self.assertEqual(app.recent_public_progress([{
            **event,'__REALTIME_TIMESTAMP':str((now-200)*1000)
        },event],now,999),now-200)

    def test_recent_progress_rejects_forged_or_incomplete_gets(self):
        now=app.POST_FAILURE_PROGRESS+30*app.HOUR
        data={'status':'d644_local_warmup_complete','orders_sent':False,
              'snapshot_rest_gets':1,'historical_rest_symbols':1,
              'historical_rolled_symbols':49}
        base={'__REALTIME_TIMESTAMP':str((now-1000)*1000),
              '_SYSTEMD_UNIT':'cia-paper-research-d498.service',
              '_TRANSPORT':'stdout','_UID':'999'}
        for bad in ({'snapshot_rest_gets':0},{'orders_sent':True},
                    {'snapshot_rest_gets':True},{'historical_rest_symbols':0},
                    {'historical_rolled_symbols':48},
                    {'historical_rolled_symbols':True},
                    {'snapshot_rest_gets':51},
                    {'historical_rest_symbols':False}):
            with self.subTest(bad=bad):
                item={**base,'MESSAGE':json.dumps({**data,**bad})}
                with self.assertRaisesRegex(app.Denied,'recent_public_progress_not_proven'):
                    app.recent_public_progress([item],now,999)

    def test_historical_halt_owner_guard_not_expired_by_static_snapshot(self):
        from types import ModuleType
        from unittest.mock import MagicMock,patch
        import sys
        mod=ModuleType('crypto_intelligence_agent.j3_independent_mark_d592')
        mod.read_review=MagicMock(return_value=None)
        mod.effective_state=MagicMock()
        t=app.POST_FAILURE_PROGRESS+100*app.HOUR
        snapshot=SimpleNamespace(mode='halted',reason='no_progress',
             block_rest=False,updated_ms=app.POST_FAILURE_PROGRESS-1000,
             not_before_ms=app.POST_FAILURE_PROGRESS-1000,
             coverage=SimpleNamespace(trade_expected=100,trade_saved=92,
                  mark_expected=200,mark_saved=199,mark_gaps=0))
        supervisor=SimpleNamespace(STATE=object(),read_state=lambda:snapshot,
                                   rest_allowed=MagicMock(return_value=True))
        with patch.dict(sys.modules,{'crypto_intelligence_agent.j3_independent_mark_d592':mod}):
            self.assertTrue(app.reviewed_history_guard(supervisor,t))
        # Root arm/execute must provide a truly recent independent journal proof;
        # this owner-only function cannot approve execution by itself.
        supervisor.rest_allowed.return_value=False
        with patch.dict(sys.modules,{'crypto_intelligence_agent.j3_independent_mark_d592':mod}):
            self.assertFalse(app.reviewed_history_guard(supervisor,t))

    def test_owner_probe_exit_65_remains_denied_and_reason_is_sanitized(self):
        from unittest.mock import patch
        denied=SimpleNamespace(returncode=65, stdout=json.dumps({
            'status':'not_confirmed','reason':'market_collection_guard_closed',
            'orders_sent':False}))
        with patch.object(app,'call',return_value=denied):
            with self.assertRaisesRegex(app.Denied,'owner_market_collection_guard_closed'):
                app.owner('_owner_probe')
        fake=SimpleNamespace(returncode=65,stdout=json.dumps({
            'status':'not_confirmed','reason':'secret-file-content',
            'orders_sent':False}))
        with patch.object(app,'call',return_value=fake):
            with self.assertRaisesRegex(app.Denied,'owner_run_or_output_failed'):
                app.owner('_owner_probe')

    def test_capture_exit_65_remains_data_error_not_success(self):
        from unittest.mock import patch
        error=SimpleNamespace(returncode=65,stdout=json.dumps({
            'status':'not_confirmed','reason':'failed_rank','orders_sent':False}))
        with patch.object(app,'call',return_value=error):
            rc,report=app.owner('_owner_capture',123,allow_dataerr=True)
        self.assertEqual(rc,65)
        self.assertEqual(report['status'],'not_confirmed')

    def test_import_is_pure_and_terminal_version_is_bound(self):
        self.assertEqual(app.ORIGINAL_CLAIM, 'e70b773df6ab62c5bc960e8713abbcfd60550fb16ec4cb88cd81dad0dd827d0c')
        self.assertGreater(app.POST_FAILURE_PROGRESS,app.ORIGINAL_TERMINAL)
        self.assertLess(app.ORIGINAL_STARTED,app.ORIGINAL_TERMINAL)
        self.assertEqual(app.D605_PIN,'6444567e3e0e4fa82c4f8c0f05d0d429703171c4')

if __name__ == '__main__':
    unittest.main()
