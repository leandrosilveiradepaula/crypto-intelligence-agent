"""D654 owner-only PAPER notification outbox. No market/order API.

A snapshot is checked by D652. Immutable entry/fill-prefix identities detect
late-arriving records and guard against restored or rewritten history.
Delivery is at-least-once: an ambiguous send/ack failure can duplicate the
same short alert reference, but never silently discard an undelivered event.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sqlite3
import stat
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, ProxyHandler, build_opener

from scripts import read_paper_operational_alerts_d652 as source

SCHEMA = 1
MAX_EVENTS = 120000
MAX_BYTES = 1024 * 1024
TOKEN = re.compile(r"[1-9][0-9]{4,19}:[A-Za-z0-9_-]{20,128}\Z")
CHAT = re.compile(r"[1-9][0-9]{0,18}\Z")
BOT_URL = "https://api.telegram.org/bot"
ENTRY = ("symbol", "side", "opened_at_ms", "entry_price", "initial_units",
         "margin_quote", "leverage")
BAD_STATUS = frozenset(("degraded", "status_stale", "unavailable", "stopped",
                        "held_only_fallback", "other_observed_status"))


def require(ok):
    if not ok:
        raise source.Unavailable("d654_unverified_state")


def encode(v):
    return json.dumps(v, ensure_ascii=True, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode()


def digest(v):
    return sha256(encode(v)).hexdigest()


def private_file(path, limit):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    try:
        s = os.fstat(fd)
        owner_private=s.st_uid==os.geteuid() and not s.st_mode&0o077
        managed=False
        # systemd on this host uses a root-owned read-only credential with
        # an ACL for the service user (0440; directory 0550).
        cred_dir=os.environ.get("CREDENTIALS_DIRECTORY")
        if (cred_dir and path==Path(cred_dir)/"telegram.json"
                and path.parent.parent==Path("/run/credentials")):
            d=path.parent.lstat()
            managed=(stat.S_ISDIR(d.st_mode) and d.st_uid==0
                     and stat.S_IMODE(d.st_mode) in (0o500,0o550)
                     and s.st_uid==0 and stat.S_IMODE(s.st_mode) in (0o400,0o440))
        require(stat.S_ISREG(s.st_mode) and (owner_private or managed)
                and s.st_nlink == 1 and s.st_size <= limit)
        with os.fdopen(os.dup(fd), "rb") as f:
            data = f.read(limit+1)
        require(len(data) <= limit)
        return data
    finally:
        os.close(fd)


def credentials(path):
    d = json.loads(private_file(path, 1024), object_pairs_hook=source.unique)
    require(type(d) is dict and set(d) == {"token", "chat_id"}
            and type(d["token"]) is str and TOKEN.fullmatch(d["token"])
            and type(d["chat_id"]) is str and CHAT.fullmatch(d["chat_id"]))
    return d


def channel(config):
    # Bind the outbox to the same bot identity and private chat, even if its
    # token is rotated. Never persist the token in the outbox or logs.
    return digest([config["token"].split(":")[0], config["chat_id"]])


class DeliveryError(Exception):
    def __init__(self, reason, delay):
        self.reason, self.delay = reason, delay
        super().__init__(reason)


def request_bot(config, method, payload):
    require(method in ("sendMessage", "getChat", "getUpdates"))
    require(TOKEN.fullmatch(config["token"]))
    try:
        req = Request(BOT_URL+config["token"]+"/"+method, data=encode(payload),
                      headers={"Content-Type":"application/json"}, method="POST")
        opener = build_opener(ProxyHandler({}), source.NoRedirect())
        with opener.open(req, timeout=8) as response:
            raw = response.read(MAX_BYTES+1)
        require(len(raw) <= MAX_BYTES)
        result = json.loads(raw, object_pairs_hook=source.unique)
        require(type(result) is dict and result.get("ok") is True)
        return result["result"]
    except HTTPError as e:
        # Never log exception URLs or raw Telegram responses (token/private data).
        if e.code == 429:
            delay = 60
            try:
                raw = e.read(16385)
                retry = json.loads(raw).get("parameters",{}).get("retry_after")
                if type(retry) is int:
                    delay = max(60, min(86400, retry))
            except (OSError, ValueError, AttributeError):
                pass
            finally:
                e.close()
            raise DeliveryError("rate_limited",delay) from None
        code = e.code
        e.close()
        raise DeliveryError("telegram_rejected" if 400 <= code < 500 else
                            "delivery_unconfirmed",3600 if 400 <= code < 500 else 120) from None
    except (URLError, OSError, ValueError, KeyError, TypeError, ArithmeticError):
        raise DeliveryError("delivery_unconfirmed",120) from None


def send(config, body):
    require(type(body) is str and 1 <= len(body) <= 3900)
    result = request_bot(config,"sendMessage",{"chat_id":config["chat_id"],
                         "text":body,"protect_content":True,
                         "allow_paid_broadcast":False})
    if (type(result) is not dict or type(result.get("message_id")) is not int
            or result["message_id"] <= 0 or type(result.get("chat")) is not dict
            or result["chat"].get("type") != "private"
            or str(result["chat"].get("id")) != config["chat_id"]):
        raise DeliveryError("delivery_unconfirmed",120)
    return result["message_id"]


def verify_private_chat(config):
    result = request_bot(config,"getChat",{"chat_id":config["chat_id"]})
    require(type(result) is dict and result.get("type") == "private"
            and str(result.get("id")) == config["chat_id"])


def paired_chat(token, nonce, updates):
    """Exactly one matching owner-sent nonce in a private conversation.

    No usernames are trusted, no automatic selection of the first chat,
    and no webhook or Telegram message history is modified.
    """
    require(type(token) is str and TOKEN.fullmatch(token)
            and type(nonce) is str and re.fullmatch(r"CIA-[a-f0-9]{24}",nonce)
            and type(updates) is list and len(updates)<=100)
    ids=set()
    for u in updates:
        require(type(u) is dict)
        m=u.get("message")
        if type(m) is not dict or m.get("text")!=nonce:
            continue
        chat=m.get("chat")
        sender=m.get("from")
        require(type(chat) is dict and chat.get("type")=="private"
                and type(chat.get("id")) is int and CHAT.fullmatch(str(chat["id"]))
                and type(sender) is dict and sender.get("id")==chat["id"]
                and sender.get("is_bot") is False)
        ids.add(str(chat["id"]))
    require(len(ids)==1)
    return {"token":token,"chat_id":next(iter(ids))}


def connect(path):
    parent = path.parent
    s = parent.lstat()
    require(stat.S_ISDIR(s.st_mode) and s.st_uid == os.geteuid()
            and stat.S_IMODE(s.st_mode) == 0o700)
    if path.exists() or path.is_symlink():
        s=path.lstat()
        require(stat.S_ISREG(s.st_mode) and s.st_uid==os.geteuid()
                and stat.S_IMODE(s.st_mode)==0o600 and s.st_nlink==1
                and s.st_size<=256*1024*1024)
    db = sqlite3.connect(path, timeout=1)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA synchronous=FULL")
    db.execute("PRAGMA journal_mode=DELETE")
    require(stat.S_IMODE(path.lstat().st_mode) == 0o600)
    db.executescript("""
        CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY,v TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS positions(k TEXT PRIMARY KEY,entry TEXT NOT NULL,
            fills INTEGER NOT NULL,prefix TEXT NOT NULL,closed INTEGER NOT NULL,
            funding TEXT);
        CREATE TABLE IF NOT EXISTS outbox(id TEXT PRIMARY KEY,body TEXT NOT NULL,
            next_at INTEGER NOT NULL,attempts INTEGER NOT NULL DEFAULT 0,
            ack INTEGER,last_error TEXT);
    """)
    return db


def get_meta(db,k):
    row=db.execute("SELECT v FROM meta WHERE k=?",(k,)).fetchone()
    return row[0] if row else None


def put_meta(db,k,v):
    db.execute("INSERT INTO meta VALUES(?,?) ON CONFLICT(k) DO UPDATE SET v=excluded.v",
               (k,v))


def stamp(ms):
    return datetime.fromtimestamp(ms/1000,timezone.utc).strftime("%d/%m %H:%M:%S UTC")


def queue(db,key,title,lines):
    ref=digest(key)
    body="CIA | SIMULAÇÃO PAPER\n"+title+"\n"+"\n".join(lines)+"\nRef. "+ref[:12]
    require(len(body)<=3900)
    db.execute("INSERT INTO outbox(id,body,next_at) VALUES(?,?,0)",(ref,body))


def fetch_snapshot():
    until=time.time_ns()//1000000
    t=source.read_json("paper-trades")
    s=source.read_json("paper-session?limit=10")
    d=source.optional_read("paper-decision-funnel")
    o=source.optional_read("paper-operator")
    checked=source.build_report(t,s,d,o,since_ms=until-source.DAY,until_ms=until)
    return t,checked


def observe(db,t,checked,channel_id):
    require(checked["schema_version"]=="d652-paper-operational-alerts-v1"
            and checked["read_only"] is True and checked["orders_sent"] is False
            and checked["market_gets"] == 0)
    # Bind and persist baseline, all future events, and cursor in one SQLite
    # transaction; do not send historical notifications on first activation.
    with db:
        db.execute("BEGIN IMMEDIATE")
        prior_channel=get_meta(db,"channel")
        baseline=prior_channel is None
        if baseline:
            require(db.execute("SELECT count(*) FROM positions").fetchone()[0]==0
                    and db.execute("SELECT count(*) FROM outbox").fetchone()[0]==0)
            put_meta(db,"channel",channel_id)
            put_meta(db,"schema",str(SCHEMA))
        require(get_meta(db,"channel")==channel_id and get_meta(db,"schema")==str(SCHEMA))
        previous={r["k"]:r for r in db.execute("SELECT * FROM positions")}
        keys={r["key"] for r in t["rows"]}
        require(len(keys)==len(t["rows"]) and set(previous)<=keys)
        for r in t["rows"]:
            k=r["key"];entry=digest([r[x] for x in ENTRY]);fills=r["exit_fills"]
            old=previous.get(k)
            start=old["fills"] if old else 0
            closed=r["status"]=="CLOSED"
            bounds=(digest([r["net_after_funding_low_quote"],r["net_after_funding_high_quote"]])
                    if r["funding_status"]=="conditional" else None)
            if old:
                require(old["entry"]==entry and 0<=start<=len(fills)
                        and old["prefix"]==digest(fills[:start])
                        and (not old["closed"] or (closed and start==len(fills)))
                        and (old["funding"] is None or old["funding"]==bounds))
            label=r["symbol"]+" "+r["side"]+" "+str(r["leverage"])+"x"
            details=["Entrada "+r["entry_price"]+" | Margem "+r["margin_quote"]+" USDT"]
            if not baseline and old is None:
                queue(db,[k,"entry"],"Nova posição: "+label,
                      details+[stamp(r["opened_at_ms"])])
            if not baseline and len(fills)>start:
                last=fills[-1]
                lines=details+["Última saída "+last["price"],
                               "Novos fills: "+str(len(fills)-start),
                               "Saldo: "+r["remaining_units"],stamp(last["at_ms"])]
                if closed:
                    lines+=["Resultado pré-funding: "+r["net_before_funding_quote"]+" USDT"]
                    if bounds is not None:
                        lines+=["Líquido condicional: "+r["net_after_funding_low_quote"]+
                                " a "+r["net_after_funding_high_quote"]+" USDT"]
                    else:
                        lines+=["Funding pendente"]
                queue(db,[k,"exits",start,len(fills)],
                      ("Encerrada: " if closed else "Saída parcial: ")+label,lines)
            if not baseline and old and old["closed"] and old["funding"] is None and bounds is not None:
                queue(db,[k,"funding"],"Funding reconciliado: "+label,
                      ["Líquido condicional: "+r["net_after_funding_low_quote"]+
                       " a "+r["net_after_funding_high_quote"]+" USDT"])
            db.execute("INSERT INTO positions VALUES(?,?,?,?,?,?) ON CONFLICT(k) DO UPDATE SET "
                       "fills=excluded.fills,prefix=excluded.prefix,closed=excluded.closed,funding=excluded.funding",
                       (k,entry,len(fills),digest(fills),int(closed),bounds))
        op=checked["operator"]["status"]
        lease=checked["lease"]
        terminal=lease.get("last_terminal_at_ms")
        last=get_meta(db,"last_terminal")
        if terminal is not None:
            require(last is None or terminal>=int(last))
            if not baseline and last!=str(terminal) and lease.get("failure_category") not in (None,"not_reported"):
                queue(db,["terminal",terminal],"Ciclo com restrição",
                      [stamp(terminal),lease["failure_category"]])
            put_meta(db,"last_terminal",str(terminal))
        old_op=get_meta(db,"operator")
        if not baseline and op!=old_op and op in BAD_STATUS:
            queue(db,["operator",checked["sampled_at_ms"],op],"Estado operacional",[op])
        put_meta(db,"operator",op)
        if baseline:
            queue(db,["activation",channel_id],"Canal de alertas ativado",
                  ["Inventário PAPER: "+str(checked["inventory_at_read"]["positions"])+" posições",
                   "Avisos novos a partir desta fotografia. Nenhuma ordem real."])
        require(db.execute("SELECT count(*) FROM outbox").fetchone()[0]<=MAX_EVENTS)
    return baseline


def deliver(db,config,now,*,sender=send,sleep=time.sleep,limit=4):
    require(get_meta(db,"channel")==channel(config))
    delivered=0
    for i in range(limit):
        row=db.execute("SELECT * FROM outbox WHERE ack IS NULL ORDER BY rowid LIMIT 1").fetchone()
        if row is None or row["next_at"]>now:
            break
        if i:
            sleep(1.1)
        try:
            ack=sender(config,row["body"])
            require(type(ack) is int and ack>0)
        except DeliveryError as e:
            with db:
                db.execute("UPDATE outbox SET attempts=attempts+1,next_at=?,last_error=? WHERE id=?",
                           (now+e.delay*1000,e.reason,row["id"]))
            break
        with db:
            db.execute("UPDATE outbox SET attempts=attempts+1,ack=?,last_error=NULL WHERE id=?",
                       (ack,row["id"]))
        delivered+=1
    return delivered


def main(argv=None):
    import fcntl
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state-dir",type=Path,required=True)
    parser.add_argument("--credentials",type=Path,required=True)
    args=parser.parse_args(argv)
    os.umask(0o077)
    db=None;fd=None
    try:
        parent=args.state_dir.lstat()
        require(stat.S_ISDIR(parent.st_mode) and parent.st_uid==os.geteuid()
                and stat.S_IMODE(parent.st_mode)==0o700)
        fd=os.open(args.state_dir/"run.lock",os.O_CREAT|os.O_NOFOLLOW|os.O_RDWR|os.O_NONBLOCK,0o600)
        s=os.fstat(fd)
        require(stat.S_ISREG(s.st_mode) and s.st_uid==os.geteuid()
                and stat.S_IMODE(s.st_mode)==0o600 and s.st_nlink==1)
        fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        config=credentials(args.credentials)
        db=connect(args.state_dir/"outbox.sqlite")
        if get_meta(db,"channel") is None:
            verify_private_chat(config)
        trades,checked=fetch_snapshot()
        baseline=observe(db,trades,checked,channel(config))
        sent=deliver(db,config,time.time_ns()//1000000)
        pending=db.execute("SELECT count(*) FROM outbox WHERE ack IS NULL").fetchone()[0]
        print(json.dumps({"status":"d654_notification_tick","baseline":baseline,
                          "provider_acknowledged":sent,"pending":pending,
                          "orders_sent":False,"market_gets":0}))
        return 75 if pending and sent==0 else 0
    except (source.Unavailable,DeliveryError,URLError,OSError,ValueError,KeyError,
            TypeError,sqlite3.Error,ArithmeticError,RecursionError):
        print(json.dumps({"status":"d654_notification_unavailable",
                          "orders_sent":False,"market_gets":0}))
        return 65
    finally:
        if db is not None:db.close()
        if fd is not None:os.close(fd)


if __name__=="__main__":
    raise SystemExit(main())
