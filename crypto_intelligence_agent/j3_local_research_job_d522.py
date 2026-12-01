"""D522: one bounded owner-local research job, not a service or trading executor."""
from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import threading
import time
from uuid import uuid4

from .j3_combination_research_d520 import MAX_MATRIX_BYTES, REPORT_SCHEMA, parse_matrix, parse_stop_grid
from .market_data import DataValidationError
from .paper_profile_d487 import snapshot

ROOT=Path(__file__).resolve().parents[1]
DEFAULT_MATRIX=ROOT/"docs/examples/d520_indicator_research_matrix.json"
SWING_MATRIX=ROOT/"docs/examples/d523_swing_rsi_research_matrix.json"
RSI_FILTER_MATRIX=ROOT/"docs/examples/d526_rsi_filter_research_matrix.json"
JOB_SCHEMA="d522-owner-local-research-job-v1"
MAX_REPORT_BYTES=512_000
TIMEOUT_SECONDS=300


def validate_worker_report(report, fields, expected):
    """Shared worker and archived-result contract; no market access."""
    if expected not in ("exploratory_matrix_completed", "no_complete_common_paths"):
        raise DataValidationError("D522 invalid research completion status")
    flags=("orders_sent","profile_modified","out_of_sample_results_validated",
           "approved_for_live_use","financial_backtest_approved","funding_settlement_verified",
           "liquidation_verified","intrabar_path_verified","winner_selected")
    if (type(report) is not dict or report.get("schema_version")!=REPORT_SCHEMA
            or report.get("status")!=expected or report.get("public_gets")!=0
            or report.get("profile_revision")!=fields["profile_revision"]
            or report.get("horizon_hours")!=fields["horizon_hours"]
            or report.get("resolution")!=fields.get("requested_resolution","5m")
            or (report.get("resolution")=="1h" and
                report.get("manifest",{}).get("intrahour_sha256") is not None)
            or report.get("research_stop_override_bps")!=fields.get("requested_stop_bps")
            or (fields.get("requested_stop_bps") is not None and
                report.get("common_exit_policy",{}).get("stop_distance_bps")!=str(fields["requested_stop_bps"]))
            or (fields["requested_as_of_ms"] is not None
                and report.get("as_of_ms")!=fields["requested_as_of_ms"])
            or report.get("manifest",{}).get("matrix_sha256")!=fields["matrix_sha256"]
            or type(report.get("rows")) is not list
            or len(report["rows"])!=fields["strategy_count"]
            or any(report.get(flag) is not False for flag in flags)):
        raise DataValidationError("D522 report contract invalid")
    expected_grid=fields.get("requested_stop_grid_bps",[])
    if report.get("research_stop_grid_bps",[])!=expected_grid:
        raise DataValidationError("D524 worker grid mismatch")
    variants=report.get("stop_grid",[])
    if (type(variants) is not list or len(variants)!=len(expected_grid)
            or (expected_grid and report.get("scenario_count")!=fields["scenario_count"])):
        raise DataValidationError("D524 worker grid incomplete")
    if expected_grid:
        baseline={r["name"]:(r["candidates"],r["complete"]) for r in report["rows"]}
        for distance,variant in zip(expected_grid,variants):
            if (type(variant) is not dict or variant.get("stop_bps")!=distance
                    or type(variant.get("rows")) is not list
                    or len(variant["rows"])!=fields["strategy_count"]
                    or {r["name"]:(r["candidates"],r["complete"])
                        for r in variant["rows"]}!=baseline):
                raise DataValidationError("D524 inconsistent grid rows")


class ResearchBusy(RuntimeError):
    pass


class ResearchJob:
    """One process at a time, no external network, files or profile changes.

    Child executes only a fixed repository module with typed bounded inputs.
    The server binds an optional private archive. Completed results are
    saved before being published; a failed save retains the report in memory.
    """
    def __init__(self, *, policy_file:Path, history_directory:Path, archive=None):
        self._policy=policy_file
        self._history=history_directory
        self._lock=threading.Lock()
        self._state=self._status("idle")
        self._archive=archive
        self._unsaved_matrix=None

    @staticmethod
    def _status(status,**fields):
        return {"schema_version":JOB_SCHEMA,"status":status,
                "orders_sent":False,"profile_modified":False,**fields}

    def status(self):
        with self._lock:
            return dict(self._state)

    def start(self, data):
        if (type(data) is not dict or not {"horizon_hours"}<=set(data)
                or set(data)-{"horizon_hours","as_of_ms","matrix","preset","stop_bps","stop_grid_bps","resolution"}):
            raise DataValidationError("D522 invalid job request")
        horizon=data["horizon_hours"]
        resolution=data.get("resolution","5m")
        if type(resolution) is not str or resolution not in ("1h","5m"):
            raise DataValidationError("D565 invalid research resolution")
        cutoff=data.get("as_of_ms")
        preset=data.get("preset","original")
        stop=data.get("stop_bps")
        grid=parse_stop_grid(data.get("stop_grid_bps"))
        if grid and stop is not None:
            raise DataValidationError("D524 select a single stop or a grid")
        if (type(preset) is not str or preset not in ("original","swing","rsi_filter")
                or ("preset" in data and data.get("matrix") is not None)
                or (stop is not None and (type(stop) is not int or not 1 <= stop <= 1000))):
            raise DataValidationError("D523 invalid research preset or stop")
        if (type(horizon) is not int or not 1<=horizon<=12
                or (cutoff is not None and (type(cutoff) is not int
                     or not 0<cutoff<=time.time_ns()//1_000_000))):
            raise DataValidationError("D522 invalid horizon or cutoff")
        with self._lock:
            if self._state["status"]=="running":
                raise ResearchBusy("D522 one research job at a time")
            if self._archive is not None:
                # A new run may never discard a previously unsaved report.
                if self._unsaved_matrix is not None:
                    try:
                        saved={k:v for k,v in self._state.items() if k!="archive_status"}
                        self._archive.save(saved,self._unsaved_matrix)
                    except (DataValidationError,OSError,ValueError,TypeError,KeyError,ArithmeticError):
                        raise ResearchBusy("D572 previous result is not yet saved") from None
                    self._unsaved_matrix=None
                    self._state["archive_status"]="saved"
                self._archive.ensure_capacity()
            if data.get("matrix") is None:
                preset_path={"original":DEFAULT_MATRIX,"swing":SWING_MATRIX,
                             "rsi_filter":RSI_FILTER_MATRIX}[preset]
                with preset_path.open("rb") as fp:
                    raw=fp.read(MAX_MATRIX_BYTES+1)
            else:
                raw=json.dumps(data["matrix"],ensure_ascii=True,
                               sort_keys=True,separators=(",",":")).encode("ascii")
            _,profiles,_=parse_matrix(raw)
            revision=snapshot(self._policy)["revision"]
            job_id=uuid4().hex
            fields={"job_id":job_id,"horizon_hours":horizon,"requested_as_of_ms":cutoff,
                    "requested_resolution":resolution,
                    "profile_revision":revision,"matrix_sha256":sha256(raw).hexdigest(),
                    "strategy_count":len(profiles)+2,"requested_stop_bps":stop,
                    "requested_stop_grid_bps":list(grid),
                    "scenario_count":(len(profiles)+2)*max(1,len(grid))}
            self._state=self._status("running",**fields)
            # No shell, arbitrary path, credentials, network flag or user code.
            cmd=[sys.executable,"-m","scripts.run_j3_combination_research_d520",
                 "--historical-directory",str(self._history),"--policy-file",str(self._policy),
                 "--matrix-stdin","--horizon-hours",str(horizon),
                 "--expected-policy-revision",revision,"--low-priority",
                 "--resolution",resolution]
            if stop is not None:
                cmd.extend(["--research-stop-bps",str(stop)])
            if grid:
                cmd.extend(["--research-stop-grid-bps",*map(str,grid)])
            if cutoff is None:
                cmd.append("--latest-saved")
            else:
                cmd.extend(["--as-of-ms",str(cutoff)])
            try:
                thread=threading.Thread(target=self._run,args=(cmd,raw,fields),daemon=True)
                thread.start()
            except RuntimeError:
                self._state=self._status("failed",**fields,error="worker_start_failed")
            return dict(self._state)

    def _run(self,cmd,raw,fields):
        try:
            result=subprocess.run(cmd,input=raw,stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,timeout=TIMEOUT_SECONDS,check=False,cwd=ROOT)
            if result.returncode not in (0,2) or not 2<=len(result.stdout)<=MAX_REPORT_BYTES:
                raise DataValidationError("D522 worker report unavailable")
            report=json.loads(result.stdout)
            expected="exploratory_matrix_completed" if result.returncode==0 else "no_complete_common_paths"
            validate_worker_report(report,fields,expected)
            next_state=self._status("completed",**fields,report=report)
        except subprocess.TimeoutExpired:
            next_state=self._status("failed",**fields,error="research_timeout")
        except (OSError,ValueError,TypeError,AttributeError,KeyError,DataValidationError,ArithmeticError):
            next_state=self._status("failed",**fields,error="research_unavailable")
        with self._lock:
            if self._archive is not None and next_state["status"]=="completed":
                try:
                    self._archive.save(next_state,raw)
                except (DataValidationError,OSError,ValueError,TypeError,KeyError,ArithmeticError):
                    self._unsaved_matrix=raw
                    next_state["archive_status"]="not_saved"
                else:
                    self._unsaved_matrix=None
                    next_state["archive_status"]="saved"
            self._state=next_state
