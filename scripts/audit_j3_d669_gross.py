from decimal import Decimal, localcontext
from collections import Counter


def audit_gross(ledger, *, no_recovery):
    D = Decimal
    z = D(0)
    def check(condition, message):
        if not condition:
            raise ValueError(message)
    with localcontext() as ctx:
        ctx.prec = 80
        rows = ledger['records']
        check(all(type(r['closed']) is bool and r['side'] in ('LONG', 'SHORT') for r in rows), 'record types')
        closed = [r for r in rows if r['closed']]
        opened = [r for r in rows if not r['closed']]
        counts = ledger['counts']
        check(len(rows) == counts['admitted'] == ledger['closed'] + ledger['open'], 'admission counts')
        check(len(closed) == ledger['closed'] == counts['closed'] and len(opened) == ledger['open'], 'closure counts')
        check(counts['opportunities'] == counts['admitted'] + counts['occupied'] + counts.get('insufficient_capital', 0), 'opportunity counts')
        for r in rows:
            check(all(D(r[k]) == z for k in ('fees_quote', 'slippage_quote', 'funding_quote')), 'zero gross costs')
            check(D(r['gross_quote']) == D(r['realized_net_quote']), 'record realized')
            check(sum((D(f['gross_quote']) for f in r['fills']), z) == D(r['gross_quote']), 'fill gross')
            check(all(D(f['fee_quote']) == z and D(f['slippage_quote']) == z for f in r['fills']), 'fill costs')
            check(D(r['total_invested_quote']) == D(r['initial_invested_quote']) + D(r['reinforcement_invested_quote']), 'allocation')
            check(not r['closed'] or (D(r['remaining']) == z and D(r['unrealized_gross_quote']) == z), 'closed residual')
            if no_recovery:
                check(r['reinforcement_at_ms'] is None and D(r['reinforcement_invested_quote']) == z, 'no reinforcement')
                check(r['targets_reached'] == len(r['fills']), 'four-partial record')
        fields = {'realized_net_pnl_quote': 'realized_net_quote', 'unrealized_quote': 'unrealized_gross_quote', 'gross_realized_quote': 'gross_quote', 'fees_quote': 'fees_quote', 'slippage_quote': 'slippage_quote', 'funding_quote': 'funding_quote', 'total_allocated_entry_margin_quote': 'total_invested_quote'}
        for out, field in fields.items():
            check(sum((D(r[field]) for r in rows), z) == D(ledger[out]), 'aggregate ' + out)
        check(D(ledger['marked_net_pnl_quote']) == D(ledger['realized_net_pnl_quote']) + D(ledger['unrealized_quote']), 'marked identity')
        check(sum((D(r['realized_net_quote']) for r in closed), z) == D(ledger['closed_net_quote']), 'closed total')
        check(sum((D(r['realized_net_quote']) for r in opened), z) == D(ledger['open_realized_net_quote']), 'open realized')
        check(sum(D(r['realized_net_quote']) > z for r in closed) == ledger['wins'], 'wins')
        check(sum(D(r['realized_net_quote']) < z for r in closed) == ledger['losses'], 'losses')
        check(sum(D(r['realized_net_quote']) == z for r in closed) == ledger['flat'], 'flat')
        check([sum(r['targets_reached'] >= i for r in rows) for i in range(1, 5)] == ledger['target_hits'], 'target hits')
        check(dict(Counter(r['status'] for r in closed)) == ledger['closed_by'], 'exit reasons')
        result = {}
        for side in ('LONG', 'SHORT'):
            subset = [r for r in rows if r['side'] == side]
            result[side] = {'closed': sum(r['closed'] for r in subset), 'open': sum(not r['closed'] for r in subset), 'marked': sum((D(r['realized_net_quote']) + D(r['unrealized_gross_quote']) for r in subset), z)}
        check(sum((v['marked'] for v in result.values()), z) == D(ledger['marked_net_pnl_quote']), 'direction conservation')
        return result


def main():
    if not __debug__:
        raise RuntimeError("D669 audit requires non-optimized Python; safety checks must remain enabled")
    import argparse
    import base64
    import hashlib
    import json
    import os
    from pathlib import Path
    import shutil
    import subprocess
    import sys
    import time
    import urllib.request

    parser = argparse.ArgumentParser(description='Bounded owner-only D669 gross ledger audit; no replay, imports or service changes.')
    parser.add_argument('--confirm-d669-gross-audit', action='store_true')
    parser.add_argument('--source-rehash-job', required=True)
    args = parser.parse_args()
    import re
    assert args.confirm_d669_gross_audit and re.fullmatch(r'[a-f0-9]{32}', args.source_rehash_job)
    assert os.getuid() == os.geteuid() != 0
    os.umask(0o077)
    p = Path('/home/cia-probe/agent/d666-candidate-6iqc3pgs')
    repo = p / 'repo'
    work = p / 'research-d669'
    root = work / 'd660-d669-gross'
    old = p / 'research-d666' / 'd660-d666-gross'
    runtime = '8c3ad959e468cd1538c844aecb9c0a96f5059645'
    policy = 'e798661dff9db91df399772fc27aff8ffb2f8ce5f188351ada0b47e1765087cb'
    os.chdir(repo)
    sys.path.insert(0, str(repo))
    assert subprocess.check_output(['/usr/bin/git', 'rev-parse', 'HEAD'], text=True).strip() == runtime
    assert not subprocess.check_output(['/usr/bin/git', 'status', '--porcelain'], text=True).strip()

    def blob(sha):
        result = subprocess.run(['/usr/bin/git', 'cat-file', 'blob', sha], capture_output=True)
        if result.returncode == 0:
            source = result.stdout
        else:
            request = urllib.request.Request('https://api.github.com/repos/leandrosilveiradepaula/crypto-intelligence-agent/git/blobs/' + sha, headers={'User-Agent': 'CIA-owner-offline-research'})
            with urllib.request.urlopen(request, timeout=15) as response:
                obj = json.load(response)
            assert obj['sha'] == sha and obj['encoding'] == 'base64'
            source = base64.b64decode(obj['content'])
        assert hashlib.sha1(b'blob ' + str(len(source)).encode() + b'\0' + source).hexdigest() == sha
        namespace = {'__name__': 'verified_pure_functions_only'}
        exec(compile(source, '<verified-blob-' + sha + '>', 'exec'), namespace)
        return namespace

    guards = blob('b195faf1f1c1634775d5c164c0ea045551cd10b6')
    helper = blob('59b9e6b7364dbc21a3f4caeb876433e81acd685b')
    from scripts.run_j3_cross_benchmark_worker_d661 import collection_budget
    from scripts.run_j3_cross_benchmark_d660 import scenario_name, load_checkpoint
    from scripts.run_j3_annual_lifecycle_d658 import read, publish, digest, raw
    from scripts.run_j3_long_history_d528 import owner_lock
    from crypto_intelligence_agent.j3_cross_benchmark_config_d660 import BenchmarkConfig
    from crypto_intelligence_agent.j4_private_paper_ws_operator_d425 import _private_directory
    helper['verify_snapshot_runtime']()
    own = guards['own_admin_unit'](Path('/proc/self/cgroup').read_text())
    state = guards['system_read'](own, 'show', '-p', 'ActiveState', '--value', 'cia-cross-benchmark-d661.service')
    budget = collection_budget(720, read=lambda *a: guards['system_read'](own, *a)) if state == 'inactive' else 0
    print('D669_AUDIT_GUARD', state, budget, flush=True)
    if not budget:
        print('D669_AUDIT_DEFERRED_NO_WRITES', flush=True)
        return 0
    deadline = time.monotonic() + budget - 25
    dest = work / 'verified-gross-result-snapshots'
    for directory in (p, repo, work, root, old, dest):
        _private_directory(directory)
    assert shutil.disk_usage(work).free >= 2 * 1024**3
    with owner_lock(p / 'research-d666'), owner_lock(work), owner_lock(root), owner_lock(old):
        cfg_raw = (root / 'config.json').read_bytes()
        old_raw = (old / 'config.json').read_bytes()
        assert hashlib.sha256(cfg_raw).hexdigest() == '30ccaec94f06e556c180a7ef99ad20b8c8b5660eec116f7c56121b1ab78fc26f'
        assert hashlib.sha256(old_raw).hexdigest() == 'e08de2fd4c23e4d92ac4bc12eb18ab7529d759e9b88e2c16363bd56b72994928'
        assert hashlib.sha256((root / 'policy.json').read_bytes()).hexdigest() == policy == hashlib.sha256((old / 'policy.json').read_bytes()).hexdigest()
        cfg = BenchmarkConfig.parse(cfg_raw)
        ocfg = BenchmarkConfig.parse(old_raw)
        c, ch = read(root / 'contract.json')
        m, mh = read(root / 'observations.json')
        oc, och = read(old / 'contract.json')
        om, omh = read(old / 'observations.json')
        proof, ph = read(root / 'paired-source-proof.json')
        assert (ch, mh, och, omh, ph) == (
            '2a3f518759a9bb2bcafa6e0c4013c30fdf141ae163a4a7eae1dafe46e545935e',
            'f645075acd9cd5c77aa019318a4c808400fe7ecf869f69c8ad40283693c72ca2',
            '7b162c41f2c0a53bd37aeead3ca5f5c5696c33e44811512dd8b002e2b1ce20c0',
            '75f041dba3c41474d683a935a85f0b60e1132c2ce1c03c732bd64b1d713b7320',
            'f8251e51e293ddeff2e9ea1bfccc3f520b00019a4fb539a116ec667eaf568fb7')
        assert c['code_sha'] == oc['code_sha'] == runtime and c['profile_revision'] == oc['profile_revision'] == policy
        assert c['config'] == cfg.document and oc['config'] == ocfg.document
        assert {k: v for k, v in cfg.document.items() if k != 'recovery'} == {k: v for k, v in ocfg.document.items() if k != 'recovery'}
        assert cfg.document['recovery'] is None and cfg.terms.capital_nonbinding and not cfg.terms.costs.enabled
        assert c['start_ms'] == oc['start_ms'] and c['end_ms'] == oc['end_ms'] and c['members'] == oc['members']
        assert len(m['symbols']) == 49 and set(m['symbols']) == set(om['symbols']) == set(c['members'])
        template, th = read(dest / 'c23885810620dc65fce31c8803daa2608a98a41533dd88ce6414a39d53d14c6c.json')
        assert th == 'c12bd9b6fa2d2dabe1c82c53981928b63b976a374c99edaa1ad1130e36d38a9e'
        assert template['schema'] == 'd669-gross-verified-result-snapshot-v1' and template['runtime'] == runtime and template['contract'] == c and template['manifest'] == m and template['paired_source_proof'] == proof
        rows, pending, reports = [], [], {}
        for strategy in cfg.strategies:
            for stop in cfg.stops:
                for order in ('adverse_first', 'favorable_first'):
                    assert time.monotonic() < deadline - 20, 'bounded audit budget exhausted; retained snapshots stay valid'
                    name = scenario_name(strategy, stop, order)
                    path = root / 'scenarios' / name
                    if not (path / 'summary.json').is_file():
                        pending.append({'strategy': strategy, 'order': order, 'status': 'not_terminal'})
                        continue
                    sh, seq, data, ledger = helper['load_verified_summary'](path, cfg, c, ch, mh, strategy, stop, order)
                    direction = audit_gross(ledger, no_recovery=True)
                    bsh, bseq, bdata, bledger = helper['load_verified_summary'](old / 'scenarios' / name, ocfg, oc, och, omh, strategy, stop, order)
                    audit_gross(bledger, no_recovery=False)
                    payload = dict(template)
                    payload.update(summary=data, summary_sha256=sh, checkpoint_count=seq, checkpoint_sha256=data['checkpoint_sha256'], records=ledger['records'])
                    snapshot_hash = digest(payload)
                    target = dest / (sh + '.json')
                    if not (target.exists() or target.is_symlink()):
                        size = len(raw({'payload': payload, 'sha256': snapshot_hash}))
                        assert size <= 64 * 1024**2 and shutil.disk_usage(work).free >= size + 2 * 1024**3
                        assert publish(target, payload) == snapshot_hash
                    saved, reread = read(target)
                    assert reread == snapshot_hash and digest(saved) == snapshot_hash
                    metrics = {k: v for k, v in ledger.items() if k != 'records'}
                    reports[(strategy, order)] = metrics
                    with localcontext() as ctx:
                        ctx.prec = 80
                        delta = Decimal(ledger['marked_net_pnl_quote']) - Decimal(bledger['marked_net_pnl_quote'])
                    row = {'strategy': strategy, 'order': order, 'summary_sha256': sh, 'snapshot_sha256': snapshot_hash, 'checkpoint_count': seq, 'bytes': target.stat().st_size, 'records': len(ledger['records']), 'metrics': metrics, 'direction': direction, 'baseline_summary_sha256': bsh, 'baseline_marked_quote': bledger['marked_net_pnl_quote'], 'delta_no_recovery_minus_3x': delta}
                    rows.append(row)
                    print('D669_GROSS_RECONCILED', json.dumps({'strategy': strategy, 'order': order, 'closed': ledger['closed'], 'open': ledger['open'], 'marked': ledger['marked_net_pnl_quote'], 'baseline': bledger['marked_net_pnl_quote'], 'snapshot': snapshot_hash}, default=str, sort_keys=True), flush=True)
        differences = {}
        for strategy in cfg.strategies:
            a = reports.get((strategy, 'adverse_first'))
            b = reports.get((strategy, 'favorable_first'))
            if a is not None and b is not None:
                differences[strategy] = [key for key in sorted(set(a) | set(b)) if key != 'intrabar_order' and a.get(key) != b.get(key)]
        receipt = {'schema': 'd669-gross-ledger-reconciled-audit-v2', 'runtime': runtime, 'contract_sha256': ch, 'manifest_sha256': mh, 'paired_source_sha256': ph, 'source_rehash_job': args.source_rehash_job, 'source_rehash_repeated_in_audit': False, 'arithmetic': 'Decimal80 records, fills, counts, allocations, directions, totals and zero gross costs PASS', 'rows': rows, 'pending': pending, 'intrabar_metric_differences': differences, 'snapshot_count': len(rows), 'snapshot_bytes': sum(r['bytes'] for r in rows), 'alternative_records': sum(r['records'] for r in rows), 'market_acquisition': False, 'catalogue_imported': False, 'orders_sent': False}
        h = digest(receipt)
        out = work / ('ledger-audit-gross-' + h + '.json')
        if not (out.exists() or out.is_symlink()):
            assert publish(out, receipt) == h
        saved, actual = read(out)
        assert actual == h and digest(saved) == h
        print('D669_GROSS_AUDIT_RECEIPT', h, len(rows), len(pending), receipt['snapshot_bytes'], receipt['alternative_records'], flush=True)
        print('D669_INTRABAR_DIFFERENCES', json.dumps(differences, sort_keys=True), flush=True)
    print('D669_GROSS_AUDIT_TERMINAL', flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
