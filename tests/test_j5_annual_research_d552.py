"""D552 financial projection and owner loopback boundary tests."""
from hashlib import sha256
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import MagicMock, Mock, patch
from types import SimpleNamespace
import unittest

from crypto_intelligence_agent.j5_annual_research_d552 import (
    project_annual_report, project_annual_comparison, read_annual_results,
)
from crypto_intelligence_agent.market_data import DataValidationError
from scripts.serve_paper_profile_lab_d487 import OwnerPaperProfileHandler
from scripts import compare_j3_annual_resolution_d550 as reader_module
from test_j3_resolution_comparison_d550 import report, raw


class AnnualResultsTests(unittest.TestCase):
    def test_projection_only_sanitized_aggregates(self):
        source=raw(report("1h"))
        out=project_annual_report(source,"1h")
        self.assertEqual(out["scenario_count"],240)
        self.assertEqual(out["sign_counts"],{"positive":240,"negative":0,"mixed":0,"unavailable":0})
        self.assertEqual(len(out["sign_counts_by_horizon"]),5)
        self.assertTrue(all(x=={"positive":48,"negative":0,"mixed":0,"unavailable":0}
                            for x in out["sign_counts_by_horizon"].values()))
        self.assertEqual(out["source_report_sha256"],sha256(source).hexdigest())
        self.assertEqual(len(out["rows"]),240)
        self.assertEqual(len(out["paired_exit_comparisons"]),600)
        self.assertTrue(all(p["status"]=="full_match_conditional_comparison"
                            for p in out["paired_exit_comparisons"]))
        self.assertEqual(out["paired_exit_comparisons"][0]["left_minus_right_quote"],["-4","4"])
        self.assertNotIn("manifest",out)
        self.assertNotIn("ASSET0USDT",json.dumps(out))
        self.assertFalse(out["winner_selected"])
        self.assertFalse(out["portfolio_simulated"])
        self.assertEqual(out["rows"][0]["conditional_net_range_quote"],["8","12"])
        self.assertEqual(out["rows"][0]["conditional_mean_per_complete_path_quote"],
                         ["2.000000000000","3.000000000000"])
        self.assertEqual(out["rows"][0]["orders"]["adverse_first"]["open_at_horizon"],1)
        self.assertEqual(out["rows"][0]["orders"]["adverse_first"]["stress"]["150"]["evaluated"],4)

    def test_comparison_view_preserves_coverage_and_uncertainty(self):
        a,b=raw(report("1h")),raw(report("5m",3,"-3"))
        out=project_annual_comparison(a,b)
        self.assertEqual(out["schema_version"],"d553-annual-comparison-view-v1")
        self.assertEqual(out["resolution"],"comparison")
        self.assertEqual(out["scenario_count"],240)
        self.assertEqual(len(out["strategies"]),8)
        self.assertEqual(len(out["exit_variants"]),6)
        self.assertEqual(out["conditional_sign_transitions_by_horizon"]["48"],
                         {"positive_to_negative":48})
        row=out["rows"][0]
        self.assertEqual(row["hourly"]["conditional_net_range_quote"],["8","12"])
        self.assertEqual(row["five_minute"]["conditional_net_range_quote"],["-6","-3"])
        self.assertEqual(row["hourly"]["complete_trade_paths"],4)
        self.assertEqual(row["five_minute"]["complete_trade_paths"],3)
        self.assertFalse(out["paired_effect_estimated"])
        self.assertFalse(out["path_membership_independently_verified"])
        self.assertFalse(out["profile_modified"])
        self.assertNotIn("plan_sha256",out)
        self.assertNotIn("ASSET0USDT",json.dumps(out))
        self.assertNotIn("paired_delta_quote",row)
        missing=project_annual_comparison(a,raw(report("5m",matched=3)))
        self.assertIsNone(missing["rows"][0]["five_minute"]["conditional_net_range_quote"])
        bad=report("5m")
        bad["profile_revision"]="0"*64
        with self.assertRaises(DataValidationError):
            project_annual_comparison(a,raw(bad))

    def test_missing_funding_is_not_zero(self):
        out=project_annual_report(raw(report("5m",matched=3)),"5m")
        self.assertEqual(out["sign_counts"]["unavailable"],240)
        self.assertIsNone(out["rows"][0]["conditional_net_range_quote"])
        self.assertIsNone(out["rows"][0]["conditional_mean_per_complete_path_quote"])
        self.assertTrue(all(p["left_minus_right_quote"] is None
                            for p in out["paired_exit_comparisons"]))
        self.assertEqual(out["rows"][0]["orders"]["adverse_first"]["funding_unavailable_paths"],1)

    def test_reject_wrong_resolution_partition_and_invalid_grid(self):
        with self.assertRaises(DataValidationError):
            project_annual_report(raw(report("1h")),"5m")
        for changes in ({"partition":"holdout"},{"requested_days":90},{"scenario_count":239},
                        {"stop_grid_bps":[200]},{"winner_selected":True}):
            with self.subTest(changes=changes), self.assertRaises(DataValidationError):
                project_annual_report(raw(dict(report("1h"),**changes)),"1h")
        with self.assertRaises(DataValidationError):
            project_annual_report(b'{"x":1,"x":2}',"1h")

    @unittest.skipUnless(os.name=="posix" and getattr(os,"geteuid",lambda:0)()!=0,
                         "POSIX unprivileged private report storage")
    def test_fixed_names_private_read_and_ambiguity(self):
        with TemporaryDirectory() as tmp:
            home=Path(tmp)
            home.chmod(0o700)
            hourly=home/"annual-20261126T130600-123.json"
            hourly.write_bytes(raw(report("1h")))
            hourly.chmod(0o600)
            self.assertEqual(read_annual_results(home,"1h")["scenario_count"],240)
            with self.assertRaises(OSError):
                read_annual_results(home,"5m")
            with self.assertRaises(OSError):
                read_annual_results(home,"comparison")
            fine=home/"annual5m-d547.json"
            fine.write_bytes(raw(report("5m")))
            fine.chmod(0o600)
            self.assertEqual(read_annual_results(home,"5m")["resolution"],"5m")
            self.assertEqual(read_annual_results(home,"comparison")["scenario_count"],240)
            with self.assertRaises(DataValidationError):
                read_annual_results(home,"../")
            hourly.chmod(0o644)
            with self.assertRaises((DataValidationError,OSError,ValueError)):
                read_annual_results(home,"1h")
            hourly.chmod(0o600)
            another=home/"annual-20261126T130600-456.json"
            another.write_bytes(hourly.read_bytes())
            another.chmod(0o600)
            with self.assertRaises(DataValidationError):
                read_annual_results(home,"1h")

    def test_read_allocates_only_observed_size_plus_one(self):
        data=b'{"test":1}'
        path=Path.cwd()/"report.json"
        before=SimpleNamespace(st_dev=1,st_ino=2,st_size=len(data),
                               st_mtime_ns=3,st_ctime_ns=4)
        stream=MagicMock()
        stream.__enter__.return_value=stream
        stream.read.return_value=data
        with patch.object(reader_module,"_private_directory",return_value=path.parent), \
             patch.object(reader_module,"_owner_file",return_value=7), \
             patch.object(reader_module.os,"fdopen",return_value=stream), \
             patch.object(reader_module.os,"fstat",return_value=before):
            self.assertEqual(reader_module.read_private_report(path),data)
            stream.read.assert_called_once_with(len(data)+1)
            stream.read.return_value=data+b" "
            with self.assertRaises(ValueError):
                reader_module.read_private_report(path)
        changed=SimpleNamespace(**vars(before))
        changed.st_ctime_ns+=1
        stream.read.return_value=data
        with patch.object(reader_module,"_private_directory",return_value=path.parent), \
             patch.object(reader_module,"_owner_file",return_value=7), \
             patch.object(reader_module.os,"fdopen",return_value=stream), \
             patch.object(reader_module.os,"fstat",side_effect=[before,changed]):
            with self.assertRaises(ValueError):
                reader_module.read_private_report(path)

    def test_memory_pressure_returns_unavailable_without_fabricated_result(self):
        obj=object.__new__(OwnerPaperProfileHandler)
        obj._allowed=Mock(return_value=True)
        obj._respond=Mock()
        obj.path="/api/annual-research/comparison"
        with patch.object(OwnerPaperProfileHandler,"annual_report_directory",Path.cwd()), \
             patch("scripts.serve_paper_profile_lab_d487.read_annual_results",
                   side_effect=MemoryError):
            obj.do_GET()
        obj._respond.assert_called_once_with(503,{"status":"annual_report_unavailable",
                                                  "orders_sent":False})

    def test_handler_routes_are_explicit_and_disabled_by_default(self):
        obj=object.__new__(OwnerPaperProfileHandler)
        obj._allowed=Mock(return_value=True)
        obj._respond=Mock()
        obj.path="/api/annual-research/1h"
        with patch.object(OwnerPaperProfileHandler,"annual_report_directory",None), \
             patch("scripts.serve_paper_profile_lab_d487.read_annual_results") as reader:
            obj.do_GET()
            obj._respond.assert_called_once_with(503,{"status":"annual_report_reader_disabled",
                                                      "orders_sent":False})
            reader.assert_not_called()
        obj._respond.reset_mock()
        with patch.object(OwnerPaperProfileHandler,"annual_report_directory",Path("/private")), \
             patch("scripts.serve_paper_profile_lab_d487.read_annual_results",
                   return_value={"rows":[]}) as reader:
            obj.do_GET()
            reader.assert_called_once_with(Path("/private"),"1h")
            obj._respond.assert_called_once_with(200,{"rows":[]})
            reader.reset_mock()
            obj.path="/api/annual-research/comparison"
            obj.do_GET()
            reader.assert_called_once_with(Path("/private"),"comparison")
            reader.reset_mock()
            obj.path="/api/annual-research/../5m"
            obj.do_GET()
            reader.assert_not_called()
        obj._respond.reset_mock()
        obj._allowed.return_value=False
        obj.path="/api/annual-research/1h"
        obj.do_GET()
        obj._respond.assert_called_once_with(403,{"status":"loopback_only"})


if __name__=="__main__":
    unittest.main()
