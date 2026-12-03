"""Offline transaction tests; no sudo, network, systemd or private files."""
import sys
import unittest
from unittest.mock import Mock

# The actual installer is intentionally POSIX-only, like the existing E01.
if sys.platform != "win32":
    from scripts import publish_j3_reviewed_d595_once as d
else:
    d = None


@unittest.skipIf(d is None, "POSIX administrative publisher")
class PublisherTests(unittest.TestCase):
    def test_use_real_timer_deadlines_no_day_cooldown(self):
        self.assertTrue(d.timer_clear(1000, [1090,1200,1300]))
        self.assertFalse(d.timer_clear(1000,[1089,1200]))
        self.assertFalse(d.timer_clear(1000,[]))

    def test_transaction_order(self):
        io=Mock()
        proof={"status":"owner_gap_proof_pass"}
        io.probe.return_value=proof
        self.assertEqual(d.transaction(io),proof)
        self.assertEqual([x[0] for x in io.mock_calls],
                         ["swap","swap","probe","override","reload_verify"])
        self.assertEqual(io.swap.call_args_list[0].args,(d.EXEC,))
        self.assertEqual(io.swap.call_args_list[1].args,(d.POST,))
        io.rollback.assert_not_called()

    def test_any_failure_rolls_back_without_a_new_service(self):
        for stage in ("swap","probe","override","reload_verify"):
            io=Mock()
            getattr(io,stage).side_effect=d.Denied("injected")
            with self.assertRaises(d.Denied):
                d.transaction(io)
            io.rollback.assert_called_once_with()
        self.assertIn(b"--approved-executor-sha "+d.SHA.encode(),d.OVERRIDE)
        self.assertNotIn(b"PrivateNetwork",d.OVERRIDE)
        self.assertNotIn(b"Restart=",d.OVERRIDE)

    def test_second_swap_failure_also_rolls_back(self):
        io=Mock()
        io.swap.side_effect=[None,OSError("injected")]
        with self.assertRaises(OSError):
            d.transaction(io)
        io.rollback.assert_called_once_with()
        io.probe.assert_not_called()
        io.override.assert_not_called()


if __name__=="__main__":
    unittest.main()
