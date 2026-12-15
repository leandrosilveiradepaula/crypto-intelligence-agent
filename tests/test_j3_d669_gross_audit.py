import copy
import unittest
from scripts.audit_j3_d669_gross import audit_gross


def fixture():
    common = dict(fees_quote='0', slippage_quote='0', funding_quote='0', initial_invested_quote='1', total_invested_quote='1', reinforcement_invested_quote='0', reinforcement_at_ms=None)
    closed = dict(common, closed=True, side='LONG', remaining='0', gross_quote='2', realized_net_quote='2', unrealized_gross_quote='0', targets_reached=4, status='tp4', fills=[dict(gross_quote='0.5', fee_quote='0', slippage_quote='0') for _ in range(4)])
    opened = dict(common, closed=False, side='SHORT', remaining='1', gross_quote='0', realized_net_quote='0', unrealized_gross_quote='-10', targets_reached=0, status='open_at_data_end', fills=[])
    return dict(records=[closed, opened], counts=dict(admitted=2, closed=1, occupied=3, opportunities=5), closed=1, open=1, realized_net_pnl_quote='2', unrealized_quote='-10', gross_realized_quote='2', fees_quote='0', slippage_quote='0', funding_quote='0', total_allocated_entry_margin_quote='2', marked_net_pnl_quote='-8', closed_net_quote='2', open_realized_net_quote='0', wins=1, losses=0, flat=0, target_hits=[1, 1, 1, 1], closed_by={'tp4': 1})


class AuditTests(unittest.TestCase):
    def test_optimized_execution_refused_before_io(self):
        import inspect
        from scripts.audit_j3_d669_gross import main
        namespace = {}
        exec(compile(inspect.getsource(main), '<optimized-audit>', 'exec', optimize=1), namespace)
        with self.assertRaisesRegex(RuntimeError, 'non-optimized Python'):
            namespace['main']()

    def test_closed_profit_does_not_hide_open_loss(self):
        self.assertEqual(str(audit_gross(fixture(), no_recovery=True)['SHORT']['marked']), '-10')

    def test_corruption_refused(self):
        mutations = [lambda x: x.update(marked_net_pnl_quote='2'), lambda x: x.update(realized_net_pnl_quote='3'), lambda x: x['records'][0].update(fees_quote='1'), lambda x: x['records'][0]['fills'][0].update(gross_quote='1'), lambda x: x.update(target_hits=[2, 1, 1, 1]), lambda x: x['records'][0].update(reinforcement_at_ms=1), lambda x: x.update(open=0), lambda x: x.update(closed_net_quote='3'), lambda x: x.update(total_allocated_entry_margin_quote='3')]
        for mutation in mutations:
            with self.subTest(mutation=mutation):
                data = copy.deepcopy(fixture())
                mutation(data)
                with self.assertRaises(ValueError):
                    audit_gross(data, no_recovery=True)


if __name__ == '__main__':
    unittest.main(verbosity=2)
