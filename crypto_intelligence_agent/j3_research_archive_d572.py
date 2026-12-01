"""Private immutable laboratory results, separate from the PAPER profile.

D569 archives are read-only legacy inputs. New runs write only inside the
already writable owner policy directory. No data download or rerun is needed.
"""
from __future__ import annotations

import base64
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import stat
import tempfile
from threading import RLock

from .j3_combination_research_d520 import MAX_MATRIX_BYTES, parse_matrix, _unique
from .j3_local_research_job_d522 import JOB_SCHEMA, MAX_REPORT_BYTES, validate_worker_report
from .j4_private_paper_ws_operator_d425 import _private_directory, _owner_file
from .market_data import DataValidationError

SCHEMA="d572-private-lab-archive-v1"
LEGACY_SCHEMA="d569-private-lab-archive-v1"
NAME=re.compile(r"lab-([0-9a-f]{32})[.]json\Z")
ID=re.compile(r"[0-9a-f]{32}\Z")
DIGEST=re.compile(r"[0-9a-f]{64}\Z")
MAX_BYTES=800_000
MAX_FILES=128
PAGE_SIZE=12


def _decode(raw):
    def reject(_value):
        raise DataValidationError("D572 nonfinite JSON")
    return json.loads(raw,object_pairs_hook=_unique,parse_constant=reject)


def _canonical(value):
    return json.dumps(value,sort_keys=True,ensure_ascii=True,separators=(",",":"),allow_nan=False).encode("ascii")


def _hash(raw):
    return sha256(raw).hexdigest()


def _identity(value,pattern):
    return type(value) is str and pattern.fullmatch(value) is not None


def _checked_job(state, matrix, job_id):
    if (type(state) is not dict or state.get("schema_version")!=JOB_SCHEMA
            or state.get("status")!="completed" or state.get("job_id")!=job_id
            or state.get("orders_sent") is not False or state.get("profile_modified") is not False
            or not _identity(state.get("profile_revision"),DIGEST)
            or state.get("matrix_sha256")!=_hash(matrix)
            or type(state.get("horizon_hours")) is not int or not 1<=state["horizon_hours"]<=12
            or state.get("requested_resolution") not in ("1h","5m")):
        raise DataValidationError("D572 invalid archived job")
    _,profiles,labels=parse_matrix(matrix)
    if state.get("strategy_count")!=len(profiles)+2:
        raise DataValidationError("D572 matrix coverage mismatch")
    grid=state.get("requested_stop_grid_bps",[])
    if (type(grid) is not list or len(grid)>8 or len(grid)==1
            or any(type(x) is not int or not 1<=x<=1000 for x in grid)
            or any(a>=b for a,b in zip(grid,grid[1:]))
            or state.get("scenario_count")!=(len(profiles)+2)*max(1,len(grid))):
        raise DataValidationError("D572 scenario count mismatch")
    report=state.get("report")
    if type(report) is not dict:
        raise DataValidationError("D572 missing report")
    validate_worker_report(report,state,report.get("status"))
    if (type(report.get("as_of_ms")) is not int or report["as_of_ms"]<=0
            or report.get("scenario_count",state["scenario_count"])!=state["scenario_count"]
            or len({r["name"] for r in report["rows"]})!=state["strategy_count"]
            or {r["name"] for r in report["rows"]}!=set(labels)
            or any(r["label"]!=labels[r["name"]] for r in report["rows"])):
        raise DataValidationError("D572 report identities differ from matrix")
    return report


class ResearchArchive:
    def __init__(self, *, policy_file:Path):
        parent=_private_directory(policy_file.parent)
        self._home=parent/"research-results-d572"
        self._legacy=parent.parent/"paper-lab-archives"
        self._lock=RLock()

    def _directory(self, path, *, create=False):
        if create:
            try:
                path.mkdir(mode=0o700)
            except FileExistsError:
                pass
        if not path.exists() and not path.is_symlink():
            return None
        return _private_directory(path)

    def _catalogue(self):
        found={}
        for path,origin in ((self._home,"persistent"),(self._legacy,"legacy_d569")):
            directory=self._directory(path)
            if directory is None:
                continue
            # Count every directory entry, not just accepted filenames.
            with os.scandir(directory) as entries:
                for index,entry in enumerate(entries):
                    if index>=MAX_FILES+32:
                        raise DataValidationError("D572 archive directory bound exceeded")
                    m=NAME.fullmatch(entry.name)
                    if m is None:
                        continue
                    key=m.group(1)
                    if key in found or len(found)>=MAX_FILES:
                        raise DataValidationError("D572 archive count or duplicate identity")
                    meta=entry.stat(follow_symlinks=False)
                    found[key]=(directory,origin,meta.st_mtime_ns)
        return found

    def ensure_capacity(self):
        with self._lock:
            self._directory(self._home,create=True)
            if len(self._catalogue())>=MAX_FILES:
                raise DataValidationError("D572 archive capacity reached; no deletion performed")

    def _read(self, directory, origin, job_id):
        name="lab-"+job_id+".json"
        fd=_owner_file(_private_directory(directory),name)
        with os.fdopen(fd,"rb") as fp:
            before=os.fstat(fp.fileno())
            if not 2<=before.st_size<=MAX_BYTES:
                raise DataValidationError("D572 archive size outside bound")
            raw=fp.read(MAX_BYTES+1)
            after=os.fstat(fp.fileno())
            path=(directory/name).lstat()
            key=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mtime_ns,x.st_ctime_ns,x.st_nlink,x.st_uid,x.st_mode)
            if len(raw)!=before.st_size or key(before)!=key(after) or key(after)!=key(path):
                raise DataValidationError("D572 archive changed during read")
        obj=_decode(raw)
        expected=SCHEMA if origin=="persistent" else LEGACY_SCHEMA
        if (type(obj) is not dict or set(obj)!={"schema","report_sha256","matrix_sha256","report_base64","matrix_base64"}
                or obj["schema"]!=expected):
            raise DataValidationError("D572 archive envelope invalid")
        state_raw=base64.b64decode(obj["report_base64"],validate=True)
        matrix=base64.b64decode(obj["matrix_base64"],validate=True)
        if (not 2<=len(state_raw)<=MAX_REPORT_BYTES+4096 or not 2<=len(matrix)<=MAX_MATRIX_BYTES
                or _hash(state_raw)!=obj["report_sha256"] or _hash(matrix)!=obj["matrix_sha256"]):
            raise DataValidationError("D572 archive digest mismatch")
        state=_decode(state_raw)
        _checked_job(state,matrix,job_id)
        return {"job":state,"matrix":_decode(matrix),"report_sha256":obj["report_sha256"],
                "matrix_sha256":obj["matrix_sha256"],"archive_origin":origin},raw

    def save(self,state,matrix):
        job_id=state.get("job_id")
        if not _identity(job_id,ID):
            raise DataValidationError("D572 invalid job identity")
        _checked_job(state,matrix,job_id)
        state_raw=_canonical(state)
        if len(state_raw)>MAX_REPORT_BYTES+4096:
            raise DataValidationError("D572 oversized completed result")
        raw=_canonical({"schema":SCHEMA,"report_sha256":_hash(state_raw),"matrix_sha256":_hash(matrix),
            "report_base64":base64.b64encode(state_raw).decode("ascii"),
            "matrix_base64":base64.b64encode(matrix).decode("ascii")})
        if len(raw)>MAX_BYTES:
            raise DataValidationError("D572 oversized archive")
        with self._lock:
            directory=self._directory(self._home,create=True)
            found=self._catalogue()
            if job_id in found:
                d,origin,_=found[job_id]
                _,old=self._read(d,origin,job_id)
                if origin!="persistent" or old!=raw:
                    raise DataValidationError("D572 existing identity cannot be replaced")
                return
            if len(found)>=MAX_FILES:
                raise DataValidationError("D572 archive capacity reached")
            fd,temp=tempfile.mkstemp(prefix=".d572-",dir=directory)
            try:
                with os.fdopen(fd,"wb") as fp:
                    os.fchmod(fp.fileno(),0o600)
                    fp.write(raw)
                    fp.flush()
                    os.fsync(fp.fileno())
                # Exclusive publication; no replacement of a completed job.
                os.link(temp,directory/("lab-"+job_id+".json"),follow_symlinks=False)
            finally:
                os.unlink(temp)
            dfd=os.open(directory,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
            try:
                os.fsync(dfd)
            finally:
                os.close(dfd)
            _,actual=self._read(directory,"persistent",job_id)
            if actual!=raw:
                raise DataValidationError("D572 archive readback differs")

    def history(self, *, offset=0):
        if type(offset) is not int or not 0<=offset<=MAX_FILES:
            raise DataValidationError("D572 invalid page")
        with self._lock:
            found=self._catalogue()
            keys=sorted(found,key=lambda k:(found[k][2],k),reverse=True)
            rows=[]
            unavailable=0
            for key in keys[offset:offset+PAGE_SIZE]:
                directory,origin,_=found[key]
                try:
                    result,_=self._read(directory,origin,key)
                    state=result["job"]
                    rows.append({"job_id":key,"archive_origin":origin,
                                 "resolution":state["requested_resolution"],"horizon_hours":state["horizon_hours"],
                                 "as_of_ms":state["report"]["as_of_ms"],"scenario_count":state["scenario_count"],
                                 "matrix_sha256":result["matrix_sha256"]})
                except (DataValidationError,OSError,ValueError,TypeError,KeyError,ArithmeticError):
                    unavailable+=1
            return {"schema_version":"d572-lab-history-v1","status":"available","jobs":rows,
                    "offset":offset,"next_offset":offset+PAGE_SIZE if offset+PAGE_SIZE<len(keys) else None,
                    "unavailable_on_page":unavailable,"capacity":MAX_FILES,"stored_count":len(keys),
                    "orders_sent":False,"profile_modified":False}

    def get(self,job_id):
        if not _identity(job_id,ID):
            raise DataValidationError("D572 invalid archive identity")
        with self._lock:
            found=self._catalogue()
            if job_id not in found:
                raise DataValidationError("D572 archive unavailable")
            directory,origin,_=found[job_id]
            result,_=self._read(directory,origin,job_id)
            return {"schema_version":"d572-lab-result-v1","status":"available",**result,
                    "orders_sent":False,"profile_modified":False}
