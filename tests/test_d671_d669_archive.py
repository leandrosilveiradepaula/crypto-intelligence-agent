"""D671 archive tests use synthetic bars and temporary catalogues only."""
from contextlib import ExitStack, redirect_stdout
from hashlib import sha256
import io
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase, skipUnless
from unittest.mock import Mock, patch

from crypto_intelligence_agent.j3_cross_benchmark_config_d660 import BenchmarkConfig, canonical
from crypto_intelligence_agent.j3_cross_benchmark_queue_d660 import CrossBenchmarkQueue
from crypto_intelligence_agent.market_data import DataValidationError
from crypto_intelligence_agent.paper_profile_d487 import snapshot
from scripts import archive_d666_completed_research_d668 as archive
from scripts.run_j2_j4_public_paper_resident_d453 import read_owner_paper_policy
from scripts.run_j3_annual_lifecycle_d658 import publish, read, digest
from scripts.run_j3_cross_benchmark_d660 import run_scenario, write_observations, scenario_name
from scripts.run_j3_cross_benchmark_worker_d661 import run_next
from test_j3_cross_margin_d660 import T, A, bar, signal, FIVE_MS

ROOT = Path(__file__).resolve().parents[1]


class Guard(TestCase):
    def owner(self):
        stack = ExitStack()
        stack.enter_context(patch.object(archive.os, "name", "posix"))
        stack.enter_context(patch.object(archive.os, "getuid", return_value=1001, create=True))
        stack.enter_context(patch.object(archive.os, "geteuid", return_value=1001, create=True))
        return stack

    def test_d669_needs_explicit_import_consent_before_panel_or_io(self):
        with self.owner(), patch.object(archive, "installed_panel") as panel, patch.object(archive, "_private_directory") as files:
            with self.assertRaises(DataValidationError):
                archive.main(["import", "--study", "d669"])
            panel.assert_not_called()
            files.assert_not_called()

    def test_real_panel_and_original_runtime_gates_cannot_be_skipped(self):
        for failing in ("installed_panel", "verify_snapshot_runtime"):
            with self.subTest(gate=failing), self.owner(), patch.object(archive, "installed_panel"), patch.object(archive, "verify_snapshot_runtime"), patch.object(archive, "_private_directory") as files, patch.object(archive, failing, side_effect=DataValidationError("gate")):
                with self.assertRaises(DataValidationError):
                    archive.main(["import", "--study", "d669", "--confirm-completed-research-archive"])
                files.assert_not_called()

    def test_d669_cannot_recreate_snapshots_or_accept_unknown_study(self):
        with self.owner(), patch.object(archive, "_private_directory") as files:
            with self.assertRaises(DataValidationError):
                archive.main(["snapshot", "--study", "d669", "--mode", "net", "--confirm-incremental-result-snapshot"])
            files.assert_not_called()
        with self.assertRaises(DataValidationError):
            archive.study_workspace("../../other")

    def test_frozen_study_ids_are_disjoint_and_default_is_legacy(self):
        self.assertIs(archive.study_contracts("d666"), archive.CONTRACTS)
        jobs = {"d660-" + digest({"config_sha256": pins[0], "policy_revision": archive.POLICY})[:32]
                for study in ("d666", "d669") for pins in archive.study_contracts(study).values()}
        self.assertEqual(len(jobs), 4)
        for mode, rows in archive.D669_SNAPSHOTS.items():
            self.assertEqual(len(rows), 6)
            for h in (*rows.keys(), *rows.values(), *archive.D669_CONTRACTS[mode], archive.D669_PAIRS[mode][1]):
                self.assertRegex(h, r"^[0-9a-f]{64}$")


class OpenSource:
    def signals(self, strategy):
        return {T: [signal(A)]}

    def bars(self, at, symbols):
        if A not in symbols:
            return {}
        return {A: bar(at) if at == T else bar(at, lo="89", hi="103", cl="90")}


@skipUnless(os.name == "posix" and hasattr(os, "geteuid") and os.geteuid() != 0, "private owner fixture")
class ArchiveD669(TestCase):
    def setUp(self):
        old = os.umask(0o077)
        self.addCleanup(os.umask, old)
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.legacy = self.base / "research-d666"
        self.legacy.mkdir(mode=0o700)
        self.work = self.base / "research-d669"
        self.work.mkdir(mode=0o700)
        self.policy = self.base / "strategy.json"
        self.policy.write_bytes((ROOT / "docs/examples/d453_public_paper_policy.example.json").read_bytes())
        self.policy.chmod(0o600)
        self.q = CrossBenchmarkQueue(self.policy)
        self.q._root(create=True)
        self.rev = snapshot(self.policy)["revision"]
        pins, pairs, retained = {}, {}, {}
        for mode in ("gross", "net"):
            pins[mode], pairs[mode], retained[mode] = self.fixture(mode)
        stack = ExitStack()
        self.addCleanup(stack.close)
        stack.enter_context(patch.dict(archive.D669_CONTRACTS, pins, clear=True))
        stack.enter_context(patch.dict(archive.D669_PAIRS, pairs, clear=True))
        stack.enter_context(patch.dict(archive.D669_SNAPSHOTS, retained, clear=True))
        stack.enter_context(patch.object(archive, "POLICY", self.rev))
        stack.enter_context(patch.object(archive, "SOURCE", self.legacy))
        stack.enter_context(patch.object(archive, "RESERVE", 0))
        self.original = {p: sha256(p.read_bytes()).hexdigest() for p in self.work.rglob("*") if p.is_file()}

    def fixture(self, mode):
        root = self.work / ("d660-d669-" + mode)
        root.mkdir(mode=0o700)
        (root / "policy.json").write_bytes(self.policy.read_bytes())
        (root / "policy.json").chmod(0o600)
        doc = json.loads((ROOT / "docs/examples/d660_cross_benchmark.json").read_bytes())
        doc.update(bankroll_quote=None, recovery=None, stops_price_pct=[None],
                   strategies=["breakout", "minha_combinacao", "other"])
        row = doc["indicator_matrix"]["profiles"][0]
        doc["indicator_matrix"]["profiles"].append({**row, "name": "other", "label": "Other", "sma": [10, 30]})
        if mode == "net":
            doc["costs"].update(enabled=True, entry_fee_bps="5.5", exit_fee_bps="5.5",
                                entry_slippage_bps="3", exit_slippage_bps="3", funding_mode="observed_open_mark")
        config = canonical(doc)
        (root / "config.json").write_bytes(config)
        (root / "config.json").chmod(0o600)
        cfg = BenchmarkConfig.parse(config)
        _, labels, _ = cfg.policies(read_owner_paper_policy(root / "policy.json"))
        frozen = snapshot(root / "policy.json")
        members = [A] + [f"T{i}USDT" for i in range(48)]
        contract = {"config": doc, "code_sha": archive.RUNTIME, "plan": archive.PLAN, "labels": labels,
                    "profile_revision": self.rev, "research_profile": frozen["research"], "orders_sent": False,
                    "start_ms": T, "end_ms": T + 2 * FIVE_MS, "members": members}
        ch = publish(root / "contract.json", contract)
        ob = root / "observations"
        ob.mkdir(mode=0o700)
        manifest = {"contract_sha256": ch, "symbols": {
            s: write_observations(ob / (s + ".sqlite"), {"contract_sha256": ch, "symbol": s},
                                  [bar(T), bar(T + FIVE_MS, lo="89", hi="103", cl="90")], []) for s in members}}
        mh = publish(root / "observations.json", manifest)
        pair = {"schema": archive.D669_PAIRS[mode][0], "contract_sha256": ch, "manifest_sha256": mh,
                "code_sha": archive.RUNTIME, "orders_sent": False}
        ph = publish(root / "paired-source-proof.json", pair)
        snapshots = self.work / ("verified-gross-result-snapshots" if mode == "gross" else "verified-result-snapshots")
        snapshots.mkdir(mode=0o700)
        scenarios = root / "scenarios"
        scenarios.mkdir(mode=0o700)
        hashes = {}
        for strategy in cfg.strategies:
            for order in archive.ORDERS:
                p = scenarios / scenario_name(strategy, None, order)
                p.mkdir(mode=0o700)
                run_scenario(p, OpenSource(), cfg.terms, contract_sha=ch, stage_sha=mh,
                             strategy=strategy, stop=None, order=order, start=T,
                             end=T + 2 * FIVE_MS, deadline=10, clock=lambda: 0)
                sh, seq, data, ledger = archive.load_verified_summary(p, cfg, contract, ch, mh, strategy, None, order)
                self.assertFalse(data["all_positions_closed"])
                body = {"schema": "d669-gross-verified-result-snapshot-v1" if mode == "gross" else "d669-verified-result-snapshot-v1",
                        "contract": contract, "contract_sha256": ch, "manifest": manifest, "manifest_sha256": mh,
                        "summary": data, "summary_sha256": sh, "checkpoint_count": seq,
                        "checkpoint_sha256": data["checkpoint_sha256"], "records": ledger["records"],
                        "paired_source_sha256": ph, "orders_sent": False}
                hashes[sh] = publish(snapshots / (sh + ".json"), body)
        return (sha256(config).hexdigest(), ch, mh), (pair["schema"], ph), hashes

    def root(self, mode="gross"):
        return self.work / ("d660-d669-" + mode)

    def unchanged(self):
        for path, h in self.original.items():
            self.assertEqual(sha256(path.read_bytes()).hexdigest(), h)

    def test_both_modes_copy_project_and_reimport_without_execution(self):
        before = self.policy.read_bytes()
        rows = archive.import_completed(self.q, self.work, study="d669")
        self.assertEqual(len(rows), 2)
        self.assertEqual(len({row["job"] for row in rows}), 2)
        stamps = {}
        for row in rows:
            target = self.q.root / row["job"]
            receipt, h = read(target / archive.RECEIPT)
            stamps[row["job"]] = (target / archive.RECEIPT).stat().st_mtime_ns
            self.assertEqual(h, row["import_receipt_sha256"])
            self.assertEqual(receipt["study"], "d669")
            self.assertEqual(receipt["retained_snapshots"], archive.D669_SNAPSHOTS[row["mode"]])
            self.assertFalse(receipt["execution_requested"])
            status = self.q.status(row["job"])
            self.assertEqual(status["completed"], 6)
            self.assertEqual(status["status"], "finished_scenarios")
            self.assertIsNone(status["run_request_sha256"])
            self.assertFalse((target / "run-request.json").exists())
            self.assertFalse((target / "dispatch").exists())
        again = archive.import_completed(self.q, self.work, study="d669")
        self.assertEqual(rows, again)
        for row in again:
            self.assertEqual((self.q.root / row["job"] / archive.RECEIPT).stat().st_mtime_ns, stamps[row["job"]])
        runner = Mock()
        self.assertEqual(run_next(self.q, self.work, 180, runner=runner)["status"], "no_requested_work")
        runner.assert_not_called()
        self.assertEqual(before, self.policy.read_bytes())
        self.unchanged()

    def test_missing_twelfth_summary_blocks_both_copies(self):
        target = next((self.root("net") / "scenarios").glob("*/summary.json"))
        target.unlink()
        with patch.object(archive, "copy_verified", wraps=archive.copy_verified) as copier:
            with self.assertRaises(DataValidationError):
                archive.import_completed(self.q, self.work, study="d669")
            copier.assert_not_called()
        self.assertEqual(self.q.list()["drafts"], [])
        self.assertFalse(target.exists())

    def test_changed_record_refused_even_with_new_snapshot_digest(self):
        target = next((self.work / "verified-result-snapshots").glob("*.json"))
        body, _ = read(target)
        body["records"][0]["unrealized_gross_quote"] = "999"
        target.unlink()
        new = publish(target, body)
        with patch.dict(archive.D669_SNAPSHOTS["net"], {body["summary_sha256"]: new}):
            with self.assertRaises(DataValidationError):
                archive.import_completed(self.q, self.work, study="d669")
        self.assertEqual(read(target)[1], new)
        self.assertEqual(self.q.list()["drafts"], [])

    def test_snapshot_missing_symlink_or_unpinned_change_is_not_recreated(self):
        target = next((self.work / "verified-gross-result-snapshots").glob("*.json"))
        original = target.read_bytes()
        body, _ = read(target)
        for change in ("missing", "symlink", "unregistered_annotation"):
            with self.subTest(change=change):
                target.unlink()
                if change == "symlink":
                    target.symlink_to(self.policy)
                elif change == "unregistered_annotation":
                    publish(target, {**body, "extra": True})
                with self.assertRaises((DataValidationError, OSError)):
                    archive.import_completed(self.q, self.work, study="d669")
                self.assertEqual(self.q.list()["drafts"], [])
                if target.exists() or target.is_symlink():
                    target.unlink()
                target.write_bytes(original)
                target.chmod(0o600)

    def test_changed_sqlite_or_rehashed_source_proof_is_refused(self):
        for target in (self.root() / "observations" / (A + ".sqlite"), self.root() / "paired-source-proof.json"):
            original = target.read_bytes()
            if target.suffix == ".sqlite":
                target.write_bytes(original + b"tamper")
            else:
                body, _ = read(target)
                target.unlink()
                publish(target, {**body, "unregistered": True})
            with self.assertRaises(DataValidationError):
                archive.import_completed(self.q, self.work, study="d669")
            self.assertEqual(self.q.list()["drafts"], [])
            target.write_bytes(original)

    def test_wrong_mode_or_legacy_contract_is_not_adopted(self):
        with self.assertRaises(DataValidationError):
            archive.inspect(self.root("net"), "gross", full=True, study="d669")
        with self.assertRaises(DataValidationError):
            archive.inspect(self.root(), "gross", full=True)
        self.assertEqual(self.q.list()["drafts"], [])

    def test_reimport_refuses_dispatch_or_run_request_and_keeps_it_intact(self):
        rows = archive.import_completed(self.q, self.work, study="d669")
        target = self.q.root / rows[0]["job"]
        for name in ("run-request.json", "dispatch"):
            path = target / name
            path.write_bytes(b"existing-user-intent")
            path.chmod(0o600)
            with self.assertRaises(DataValidationError):
                archive.import_completed(self.q, self.work, study="d669")
            self.assertEqual(path.read_bytes(), b"existing-user-intent")
            path.unlink()
        self.unchanged()

    def test_capacity_and_free_space_fail_before_copy(self):
        meta, request, files = archive.inspect(self.root(), "gross", full=True, study="d669")
        for condition in (patch.object(archive, "MAX_DRAFTS", 0),
                          patch.object(archive.shutil, "disk_usage", return_value=SimpleNamespace(free=0))):
            with condition, patch.object(archive, "copy_verified") as copier:
                with self.assertRaises(DataValidationError):
                    archive.publish_archive(self.q, self.root(), meta, request, files)
                copier.assert_not_called()
            self.assertEqual(self.q.list()["drafts"], [])

    def test_second_copy_interruption_preserves_first_and_retry_is_idempotent(self):
        original = archive.copy_verified
        def copy(src, dst, expected):
            if self.root("net") in src.parents:
                raise OSError("synthetic interrupted second archive")
            return original(src, dst, expected)
        with patch.object(archive, "copy_verified", side_effect=copy):
            with self.assertRaises(OSError):
                archive.import_completed(self.q, self.work, study="d669")
        self.assertEqual(len(self.q.list()["drafts"]), 1)
        first = next(self.q.root.glob("d660-*/")) / archive.RECEIPT
        stamp, data = first.stat().st_mtime_ns, first.read_bytes()
        self.assertEqual(len(archive.import_completed(self.q, self.work, study="d669")), 2)
        self.assertEqual((first.stat().st_mtime_ns, first.read_bytes()), (stamp, data))
        self.unchanged()

    def test_verify_cli_is_read_only_and_does_not_require_panel_publication(self):
        output = io.StringIO()
        with patch.object(archive, "verify_snapshot_runtime") as runtime, patch.object(archive, "installed_panel") as panel, redirect_stdout(output):
            self.assertEqual(archive.main(["verify", "--study", "d669"]), 0)
        runtime.assert_called_once()
        panel.assert_not_called()
        rows = [json.loads(line) for line in output.getvalue().splitlines()]
        self.assertEqual(len(rows), 2)
        self.assertTrue(all(row["study"] == "d669" and len(row["summaries"]) == 6 for row in rows))
        self.assertEqual(self.q.list()["drafts"], [])
        self.unchanged()
