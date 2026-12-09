"""D644 historical warmup: reuse complete causal J1 WS windows, REST for gaps.

The J1 journal and D461 REST archive are never rewritten. Current dynamic
N50 selection is still mandatory. Original WS quality, receipt and metadata
digests survive in a separate immutable J2 archive. Historical observations
are not today's decision receipt, venue authentication or trade authority.
"""
from __future__ import annotations

from contextlib import closing,contextmanager
from dataclasses import dataclass,replace
from decimal import Decimal
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sqlite3
import stat
import tempfile
import time

from .bybit_closed_stream_cache import (
    HOUR_MS, MAX_FRAME_BYTES, MAX_UTC_MS, SQLiteOfflineClosedStreamJournal,
    _validated_payload, _scope_contract_fingerprint,
)
from .bybit_linear_candle_research import stage_bybit_linear_kline
from .bybit_public_j1_transport import BoundedBybitPublicClient,J1BybitCaptureError
from .j1_n50_ws_private_cache import (
    FILE_NAME,MAX_CACHE_BYTES,MAX_CACHE_AGE_MS,load_n50_ws_dynamic_admission,
)
from .j2_dynamic_public_n50_d451 import DynamicPublicN50
from .j2_j4_paper_shutdown_d575 import check_paper_stop
from .j2_rest_n50_history_d461 import (
    _canonical,_unique,_name as rest_name,
    reopen_frozen_rest_n50_for_research,fetch_closed_rest_rows,
    _progress_identity,_load_rate_limited_progress,_save_rate_limited_progress,
)
from .j4_automatic_entry_materializer_d448 import _read_owner_bytes
from .j4_private_paper_ws_operator_d425 import _private_directory,_owner_file
from .market_data import ClosedCandle,DataGapError,DataValidationError

J1_ROOT=Path("/home/cia-probe/agent/j1-n50-ws-epochs")
EPOCH=re.compile(r"j1-n50-ws-private-([0-9]{13})\Z")
NAME=re.compile(r"local-history-d644-([a-f0-9]{18})-([0-9]{13})-w([0-9]{2,3})\.json\Z")
ROLL_NAME=re.compile(r"local-history-d649-([a-f0-9]{18})-([0-9]{13})-w([0-9]{2,3})\.json\Z")
HEX=re.compile(r"[a-f0-9]{64}\Z")
SCHEMA="d644-local-ws-rest-n50-history-v1"
ROLL_SCHEMA="d649-rolling-ws-rest-n50-history-v1"
REST="bybit_public_rest_historical_closed_unverified"
WS="bybit_public_ws_confirmed_unverified"
SOURCE="public_rest_observed_unverified"
MAX_BYTES=12_000_000
MAX_EPOCHS=8


def require(ok,reason="invalid historical warmup"):
    if not ok:
        raise DataGapError("D644 "+reason)


def digest(value):
    return type(value) is str and HEX.fullmatch(value) is not None


def _name(scope,end,hours):
    require(digest(scope) and type(end) is int and 10**12<=end<MAX_UTC_MS
            and end%HOUR_MS==0 and type(hours) is int and 24<=hours<=122)
    return f"local-history-d644-{scope[:18]}-{end}-w{hours}.json"


def _roll_name(scope,end,hours):
    return _name(scope,end,hours).replace("d644","d649",1)


def identities(scope):
    _scope_contract_fingerprint(scope)
    require(len(scope.contracts)==50)
    return {m.symbol:m.launch_time_ms for m in scope.contracts}


@dataclass(frozen=True)
class LocalN50History:
    scope_sha256:str
    window_end_ms:int
    captured_at_ms:int
    digest_sha256:str
    source_mode:str
    series:tuple
    snapshot_file:Path
    history_hours:int
    launches:tuple
    ws_symbols:tuple
    rest_gets:int
    rest_resumed:int
    rejected_epochs:int
    rolled_symbols:tuple=()

    @property
    def symbols(self):
        return tuple(s for s,_ in self.series)

    @property
    def historical_ws_count(self):
        return sum(c.quality==WS for _,bars in self.series for c in bars)


def _safe_directory(path):
    home=_private_directory(path)
    require(home.resolve(strict=True)==home,"unsafe historical directory")
    return home


def _ws_candle(data):
    return ClosedCandle(
        exchange="bybit_v5_public",market="linear_perpetual",symbol=data["symbol"],
        interval="1h",open_time_ms=data["open_ms"],close_time_ms=data["end_ms"],
        open=Decimal(data["open"]),high=Decimal(data["high"]),low=Decimal(data["low"]),
        close=Decimal(data["close"]),base_volume=Decimal(data["volume_base"]),
        quote_volume=Decimal(data["turnover_usdt"]),quality=WS)


def _rest_candles(symbol,record,start,end,captured):
    require(type(record) is dict and set(record)=={"rows","completed_at_ms","contract_observed_at_ms"})
    raw=record["rows"];completed=record["completed_at_ms"];observed=record["contract_observed_at_ms"]
    require(type(completed) is int and type(observed) is int
            and end<=completed<=captured and 0<observed<=completed
            and completed-observed<=86_400_000
            and type(raw) is list and len(raw)==(end-start)//HOUR_MS
            and all(type(row) is list and len(row)==7
                    and all(type(x) is str for x in row) for row in raw))
    page=stage_bybit_linear_kline(
        {"retCode":0,"result":{"category":"linear","symbol":symbol,"list":raw}},
        symbol=symbol,quote_currency="USDT",contract_type="LinearPerpetual",
        contract_status="Trading",contract_observed_at_ms=observed,observed_at_ms=completed,
        max_contract_age_ms=86_400_000,interval="1h",start_open_ms=start,end_open_ms=end,
        max_candles=(end-start)//HOUR_MS)
    return tuple(ClosedCandle(
        exchange="bybit_v5_public",market="linear_perpetual",symbol=symbol,interval="1h",
        open_time_ms=b.open_time_ms,close_time_ms=b.close_time_ms,
        open=b.open,high=b.high,low=b.low,close=b.close,
        base_volume=b.documented_base_volume,quote_volume=b.documented_quote_turnover,
        quality=REST) for b in page.candles)


def _companions(path):
    return tuple(path.parent/(path.name+suffix) for suffix in ("-wal","-shm","-journal"))


def _present(path):
    return path.exists() or path.is_symlink()


def _stamp(st):
    return (st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns,st.st_ctime_ns)


@contextmanager
def _read_db(path,fd,before,*,scratch=None,same_directory_j2=False):
    """Use SQLite's read snapshot when WAL/SHM already exist.

    A dormant WAL database in a read-only mount cannot create its index.
    If all companion files are absent, make a private bounded copy of a
    stable main file and open ONLY that copy as immutable. Never ignore a
    source WAL, open an original as immutable, or grant J1 write access.
    """
    wal,shm,journal=_companions(path)
    require(not _present(journal),"rollback journal present")
    active=_present(wal) or _present(shm)
    if active:
        require(_present(wal) and _present(shm),"incomplete WAL companions")
        for aux in (wal,shm):
            af=_owner_file(path.parent,aux.name);os.close(af)
        with closing(sqlite3.connect(path.as_uri()+"?mode=ro",uri=True,timeout=2)) as db:
            db.execute("PRAGMA query_only=ON");db.execute("BEGIN")
            yield db
        return
    # ProtectSystem=strict does not guarantee /tmp is writable. The real
    # motor passes its existing private J2 directory as scratch.
    if scratch is not None:
        scratch=_safe_directory(scratch)
        if same_directory_j2:
            from .j2_rolling_warmup_d649 import JOURNAL
            require(scratch==path.parent and JOURNAL.fullmatch(path.name) is not None
                    and not any(x.startswith("j1-") for x in path.parts),
                    "same-directory scratch requires an isolated J2 journal")
        else:
            require(scratch!=path.parent and path.parent not in scratch.parents,
                    "scratch cannot be inside source epoch")
    with tempfile.TemporaryDirectory(prefix="cia-d644-db-",dir=scratch) as d:
        copy=Path(d)/"history.sqlite"
        with os.fdopen(os.open(copy,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),"wb") as out:
            os.lseek(fd,0,os.SEEK_SET)
            remaining=before.st_size
            while remaining:
                block=os.read(fd,min(remaining,1024*1024))
                require(bool(block),"short historical copy")
                out.write(block);remaining-=len(block)
            require(not os.read(fd,1),"historical file grew")
        require(_stamp(os.fstat(fd))==_stamp(before) and _stamp(path.lstat())==_stamp(before)
                and not any(_present(p) for p in _companions(path)),"historical copy raced")
        with closing(sqlite3.connect(copy.as_uri()+"?mode=ro&immutable=1",uri=True,timeout=2)) as db:
            db.execute("PRAGMA query_only=ON");db.execute("BEGIN")
            require(db.execute("PRAGMA quick_check").fetchone()==("ok",),"historical copy integrity")
            yield db


def _epoch(directory,launches,start,end,as_of,*,scratch=None):
    """Replay the historical admission at its ORIGINAL clock, not current rank.

    This reader is only for historical candles. It cannot admit a subscriber.
    Each original receipt must belong to that D316 scope and current contract
    launch. A missing/expired/conflicting epoch is not a new observation.
    """
    home=_safe_directory(directory)
    raw=_read_owner_bytes(home,FILE_NAME,MAX_CACHE_BYTES)
    obj=json.loads(raw.decode("ascii"),object_pairs_hook=_unique)
    cap=obj["payload"]["captured_at_ms"]
    require(type(cap) is int and 0<cap<=as_of)
    admission=load_n50_ws_dynamic_admission(directory=home,current_at_ms=cap,
        expected_ranked_scope_sha256=obj["ranked_scope_sha256"],allow_private_scope_read=True)
    require(admission.admission is not None and admission.file_digest_sha256==sha256(raw).hexdigest())
    scope=admission.admission.ws_scope
    members={m.symbol:m for m in scope.contracts}
    # Both D314 and current D451 admit linear perpetual USDT contracts.
    allowed={s for s,m in members.items() if s in launches and
             m.launch_time_ms==launches[s] and m.base_coin+"USDT"==s
             and m.quote_coin==m.settle_coin=="USDT"}
    if not allowed:
        return admission.file_digest_sha256,{},()
    path=home/"ws-confirmed.sqlite"
    fd=_owner_file(home,path.name)
    try:
        before=os.fstat(fd)
        require(0<before.st_size<=64*1024*1024,"historical journal size")
        with _read_db(path,fd,before,scratch=scratch) as db:
            SQLiteOfflineClosedStreamJournal(path)._check_schema(db)
            symbols=tuple(sorted(allowed));marks=",".join("?" for _ in symbols)
            rows=db.execute(
                "SELECT symbol,open_ms,received_ms,registry_sha256,payload,digest "
                "FROM confirmed WHERE open_ms>=? AND open_ms<? AND received_ms<=? "
                "AND symbol IN ("+marks+") LIMIT 6101",(start,end,as_of,*symbols)).fetchall()
            require(len(rows)<=6100)
            out=[]
            for sym,op,receipt,reg,payload,dig in rows:
                d=_validated_payload(payload,dig)
                require((sym,op,receipt,reg)==(d["symbol"],d["open_ms"],d["received_ms"],d["registry_sha256"])
                        and sym in allowed and reg==scope.registry_sha256
                        and d["scope_observed_ms"]==scope.observed_at_ms
                        and d["launch_ms"]==launches[sym]
                        and start<=op<end and cap<=receipt<=min(as_of,cap+MAX_CACHE_AGE_MS),
                        "historical receipt identity")
                out.append((sym,op,payload,dig,d))
        after=path.lstat()
        require((before.st_dev,before.st_ino)==(after.st_dev,after.st_ino)
                and stat.S_ISREG(after.st_mode),"historical journal replaced")
    finally:os.close(fd)
    proof={"captured_at_ms":cap,"registry_sha256":scope.registry_sha256,
           "scope_observed_ms":scope.observed_at_ms}
    return admission.file_digest_sha256,proof,tuple(out)


def select_local_windows(*,root,launches,end,hours,as_of,stop_requested=None,scratch=None,
                         rolling_witness=None):
    """Select complete windows; optionally retain partial J1 evidence for the rolling veto."""
    require(type(launches) is dict and len(launches)==50 and all(
        type(s) is str and re.fullmatch(r"[A-Z0-9]{1,28}USDT",s)
        and type(t) is int and 0<t<=as_of for s,t in launches.items()))
    _name("0"*64,end,hours)
    require(type(as_of) is int and end<=as_of<end+HOUR_MS)
    start=end-hours*HOUR_MS
    try:
        home=_safe_directory(root)
        candidates=[]
        for path in home.iterdir():
            m=EPOCH.fullmatch(path.name)
            if m and start-MAX_CACHE_AGE_MS<=int(m[1])<=as_of:
                candidates.append((int(m[1]),path))
        candidates=sorted(candidates,reverse=True)[:MAX_EPOCHS]
    except (DataValidationError,DataGapError,OSError):
        return {},{},1
    index={};proofs={};conflicts=set();rejected=0
    for _,path in candidates:
        check_paper_stop(stop_requested)
        try:
            key,proof,rows=_epoch(path,launches,start,end,as_of,scratch=scratch)
        except (DataValidationError,DataGapError,OSError,sqlite3.DatabaseError,
                ValueError,TypeError,KeyError,UnicodeError,OverflowError):
            rejected+=1
            continue
        if not rows:continue
        proofs[key]=proof
        for sym,op,raw,dig,data in rows:
            k=(sym,op)
            candle=_ws_candle(data)
            if k in index and index[k][0]!=candle:
                conflicts.add(k)
            if k not in index or data["received_ms"]<index[k][1]:
                index[k]=(candle,data["received_ms"],[raw,dig,key])
    if rolling_witness is not None:
        require(type(rolling_witness) is dict,"rolling witness container")
        rolling_witness["conflicted_symbols"]={symbol for symbol,_ in conflicts}
        rolling_witness["candles"]={key:value[0] for key,value in index.items()
                                    if key not in conflicts}
    selected={}
    for symbol in sorted(launches):
        keys=tuple((symbol,t) for t in range(start,end,HOUR_MS))
        if all(k in index and k not in conflicts for k in keys):
            selected[symbol]=[index[k][2] for k in keys]
    used={row[2] for rows in selected.values() for row in rows}
    return selected,{k:proofs[k] for k in sorted(used)},rejected


def decode(envelope,path):
    require(type(envelope) is dict and set(envelope)=={"schema","payload","sha256"}
            and envelope["schema"] in (SCHEMA,ROLL_SCHEMA) and digest(envelope["sha256"])
            and type(envelope["payload"]) is dict
            and sha256(_canonical(envelope["payload"])).hexdigest()==envelope["sha256"])
    rolling=envelope["schema"]==ROLL_SCHEMA
    p=envelope["payload"]
    require(set(p)=={"scope_sha256","source_mode","window_end_ms","history_hours",
        "captured_at_ms","started_at_ms","launches","rows","epochs",
        "rest_gets","rest_resumed","rejected_epochs"} and p["source_mode"]==SOURCE)
    end=p["window_end_ms"];hours=p["history_hours"];cap=p["captured_at_ms"];started=p["started_at_ms"]
    require(path.name==(_roll_name if rolling else _name)(p["scope_sha256"],end,hours)
            and type(cap) is int and type(started) is int and end<=started<=cap<end+HOUR_MS)
    start=end-hours*HOUR_MS
    launch=p["launches"];rows=p["rows"];epochs=p["epochs"]
    require(type(launch) is dict and len(launch)==50 and all(
            type(s) is str and re.fullmatch(r"[A-Z0-9]{1,28}USDT",s)
            and type(t) is int and 0<t<=cap for s,t in launch.items())
            and type(rows) is dict and set(rows)==set(launch)
            and type(epochs) is dict and len(epochs)<=MAX_EPOCHS)
    for k,proof in epochs.items():
        require(digest(k) and type(proof) is dict and set(proof)=={
            "captured_at_ms","registry_sha256","scope_observed_ms"}
            and digest(proof["registry_sha256"]) and type(proof["captured_at_ms"]) is int
            and type(proof["scope_observed_ms"]) is int
            and 0<proof["scope_observed_ms"]<=proof["captured_at_ms"]<=started)
    result=[];ws_symbols=[];rolled_symbols=[];used=set()
    for symbol in sorted(launch):
        record=rows[symbol]
        require(type(record) is dict and set(record)=={"source","data"})
        if record["source"]=="ws":
            items=record["data"];bars=[]
            require(type(items) is list and len(items)==hours)
            for op,item in zip(range(start,end,HOUR_MS),items):
                require(type(item) is list and len(item)==3 and all(type(v) is str for v in item)
                        and len(item[0])<=MAX_FRAME_BYTES and item[2] in epochs)
                raw,dig,key=item;d=_validated_payload(raw,dig);proof=epochs[key]
                require(d["symbol"]==symbol and d["open_ms"]==op and d["launch_ms"]==launch[symbol]
                        and d["registry_sha256"]==proof["registry_sha256"]
                        and d["scope_observed_ms"]==proof["scope_observed_ms"]
                        and proof["captured_at_ms"]<=d["received_ms"]<=min(
                            started,proof["captured_at_ms"]+MAX_CACHE_AGE_MS))
                used.add(key);bars.append(_ws_candle(d))
            ws_symbols.append(symbol);bars=tuple(bars)
        elif rolling and record["source"]=="roll":
            from .j2_rolling_warmup_d649 import decode_roll
            bars=decode_roll(record["data"],symbol=symbol,launch=launch[symbol],
                start=start,end=end,as_of=started)
            rolled_symbols.append(symbol)
        else:
            require(record["source"]=="rest")
            bars=_rest_candles(symbol,record["data"],start,end,cap)
        require(len(bars)==hours and tuple(x.open_time_ms for x in bars)==tuple(range(start,end,HOUR_MS)))
        result.append((symbol,bars))
    require(used==set(epochs) and rolling==bool(rolled_symbols))
    rest_count=50-len(ws_symbols)-len(rolled_symbols)
    gets=p["rest_gets"];resumed=p["rest_resumed"];rejected=p["rejected_epochs"]
    require(type(resumed) is int and 0<=resumed<=rest_count and type(gets) is int
            and gets==(rest_count-resumed)*((hours+71)//72)
            and type(rejected) is int and 0<=rejected<=MAX_EPOCHS)
    return LocalN50History(p["scope_sha256"],end,cap,envelope["sha256"],SOURCE,tuple(result),
        path,hours,tuple(sorted(launch.items())),tuple(ws_symbols),gets,resumed,rejected,tuple(rolled_symbols))


def _read_envelope(home,filename):
    require(type(filename) is str and (NAME.fullmatch(filename) is not None
        or ROLL_NAME.fullmatch(filename) is not None))
    raw=_read_owner_bytes(home,filename,MAX_BYTES)
    envelope=json.loads(raw.decode("ascii"),object_pairs_hook=_unique)
    require(_canonical(envelope)==raw)
    return envelope


def reopen(*,private_j2_directory,filename):
    home=_safe_directory(private_j2_directory)
    try:
        return decode(_read_envelope(home,filename),home/filename)
    except (ValueError,TypeError,KeyError,UnicodeError,OverflowError) as exc:
        raise DataGapError("D644 invalid frozen archive") from exc


def capture_local_n50(*,snapshot,private_j2_directory,history_hours,
                      allow_public_network=False,confirm_personal_readonly_research=False,
                      confirm_region_eligible=False,confirm_public_data_rights=False,
                      serialize_rest_with_history=False,stop_requested=None,rolling_history=False):
    """Real owner opt-in only; no new request when a validated local window exists.

    Reuses D608 same-hour REST checkpoint, D539 pacing and no-retry transport.
    A legacy frozen D461 archive takes precedence if already complete.
    """
    require(all(v is True for v in (allow_public_network,confirm_personal_readonly_research,
            confirm_region_eligible,confirm_public_data_rights,serialize_rest_with_history))
            and type(rolling_history) is bool
            and type(snapshot) is DynamicPublicN50 and snapshot.source_mode==SOURCE
            and type(history_hours) is int and 24<=history_hours<=122
            and not any(s.startswith("j1-") for s in private_j2_directory.parts))
    home=_safe_directory(private_j2_directory);launches=identities(snapshot.scope)
    require(set(launches)==set(snapshot.symbols) and snapshot.scope.registry_sha256==snapshot.fingerprint_sha256)
    wall_ms=lambda:time.time_ns()//1_000_000
    check_paper_stop(stop_requested);started=wall_ms();end=started//HOUR_MS*HOUR_MS
    require(0<=started-snapshot.ticker_received_ms<=300_000)
    legacy=rest_name(snapshot.fingerprint_sha256,end,history_hours)
    path=home/_name(snapshot.fingerprint_sha256,end,history_hours)
    roll_path=home/_roll_name(snapshot.fingerprint_sha256,end,history_hours)
    if rolling_history and not (path.exists() or path.is_symlink()) and (
            roll_path.exists() or roll_path.is_symlink()):
        path=roll_path
    if path.exists() or path.is_symlink():
        frozen=reopen(private_j2_directory=home,filename=path.name)
        require(frozen.scope_sha256==snapshot.fingerprint_sha256 and frozen.window_end_ms==end
                and frozen.history_hours==history_hours and dict(frozen.launches)==launches)
        return frozen
    if (home/legacy).exists() or (home/legacy).is_symlink():
        old=reopen_frozen_rest_n50_for_research(private_j2_directory=home,filename=legacy)
        require(old.scope_sha256==snapshot.fingerprint_sha256 and old.window_end_ms==end
                and old.source_mode==SOURCE and old.history_hours==history_hours
                and set(old.symbols)==set(launches))
        return old
    witness={}
    local,proofs,rejected=select_local_windows(root=J1_ROOT,launches=launches,end=end,
        hours=history_hours,as_of=started,stop_requested=stop_requested,scratch=home,
        **({"rolling_witness":witness} if rolling_history else {}))
    identity=_progress_identity(snapshot,end,history_hours)
    records=_load_rate_limited_progress(home,identity,started)
    resumed=set(records);gets=0;rows={}
    rolled={}
    if rolling_history:
        from .j2_rolling_warmup_d649 import select_rolling_records,decode_roll
        rolled=select_rolling_records(home=home,launches=launches,end=end,hours=history_hours,
            as_of=started,excluded=set(records)|set(local)|witness.get("conflicted_symbols",set()),
            stop_requested=stop_requested)
        observed=witness.get("candles",{})
        for symbol,data in tuple(rolled.items()):
            bars=decode_roll(data,symbol=symbol,launch=launches[symbol],
                start=end-history_hours*HOUR_MS,end=end,as_of=started)
            if any((symbol,b.open_time_ms) in observed and
                   replace(b,quality=WS)!=observed[symbol,b.open_time_ms] for b in bars):
                del rolled[symbol]
    client=BoundedBybitPublicClient(serialize_with_history=True)
    try:
        for symbol in sorted(launches):
            check_paper_stop(stop_requested)
            if symbol not in records and symbol in local:
                rows[symbol]={"source":"ws","data":local[symbol]};continue
            if symbol not in records and symbol in rolled:
                rows[symbol]={"source":"roll","data":rolled[symbol]};continue
            if symbol not in records:
                raw=fetch_closed_rest_rows(client=client,symbol=symbol,
                    start_ms=end-history_hours*HOUR_MS,end_ms=end,
                    contract_observed_at_ms=snapshot.scope.observed_at_ms,
                    wall_ms=wall_ms,max_contract_age_ms=86_400_000,
                    not_before_ms=started,not_after_ms=end+HOUR_MS,stop_requested=stop_requested)
                completed=wall_ms();require(started<=completed<end+HOUR_MS)
                records[symbol]={"rows":raw,"completed_at_ms":completed,
                    "contract_observed_at_ms":snapshot.scope.observed_at_ms}
                gets+=(history_hours+71)//72
            rows[symbol]={"source":"rest","data":records[symbol]}
    except J1BybitCaptureError as exc:
        if exc.args==("provider_rate_limit_no_retry",):
            check_paper_stop(stop_requested);_save_rate_limited_progress(home,identity,records)
        raise
    check_paper_stop(stop_requested);cap=wall_ms()
    used={item[2] for row in rows.values() if row["source"]=="ws" for item in row["data"]}
    p={"scope_sha256":snapshot.fingerprint_sha256,"source_mode":SOURCE,"window_end_ms":end,
       "history_hours":history_hours,"captured_at_ms":cap,"started_at_ms":started,
       "launches":launches,"rows":rows,"epochs":{k:proofs[k] for k in used},
       "rest_gets":gets,"rest_resumed":len(resumed),"rejected_epochs":rejected}
    if rolled:path=roll_path
    envelope={"schema":ROLL_SCHEMA if rolled else SCHEMA,"payload":p,"sha256":sha256(_canonical(p)).hexdigest()}
    raw=_canonical(envelope);require(len(raw)<=MAX_BYTES)
    frozen=decode(envelope,path)
    check_paper_stop(stop_requested)
    fd,staged=tempfile.mkstemp(prefix=".d644-staged-",dir=home)
    try:
        with os.fdopen(fd,"wb") as f:
            f.write(raw);f.flush();os.fsync(f.fileno())
        os.link(staged,path,follow_symlinks=False)
        dfd=os.open(home,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        try:os.fsync(dfd)
        finally:os.close(dfd)
    finally:os.unlink(staged)
    return frozen
