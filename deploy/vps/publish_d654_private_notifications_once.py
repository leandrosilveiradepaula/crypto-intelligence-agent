#!/usr/bin/python3
"""D654 one-time private Telegram activation, only under local root/TTY gate.

Adds a separate service/timer, never replaces panel, motor, collector,
profile, firewall, VPN, SSH configuration or trading journals.
"""
from __future__ import annotations

import argparse
import getpass
import hashlib
import json
import os
from pathlib import Path
import pwd
import secrets
import socket
import stat
import subprocess
import sys
import tempfile

COMMIT="8c9112a297ea75dc6a5ea2232fdbff3c3df47967"
TREE="dfc55b039ef18d2228eeb11eca2d58588388e1da"
REMOTE="https://github.com/leandrosilveiradepaula/crypto-intelligence-agent.git"
BASE=Path("/opt/cia-paper-alerts-d654")
REPO=BASE/"repo"
CONFIG=Path("/etc/cia-paper-alerts-d654")
CRED=CONFIG/"telegram.json"
STATE=Path("/var/lib/cia-paper-alerts-d654")
SYSTEM=Path("/etc/systemd/system")
UNIT="cia-paper-alerts-d654.service"
TIMER="cia-paper-alerts-d654.timer"
MOTOR=Path("/opt/cia-paper-product/d650-motor-repo")
PANEL=Path("/opt/cia-paper-product/d649-panel-repo")
MOTOR_SHA="b8af0c3a6b5adbd0f413bfce98223f956256c7ce"
PANEL_SHA="63dd640e3227c8e1266fad50ab487cbac5713c09"
RUNTIME_PAIRS=(
    ((MOTOR,MOTOR_SHA,"e79c16120f39ecf2544bb4db2bd7605c5a97dd9c"),
     (PANEL,PANEL_SHA,"ff237f94b960c527eae0a10e2b1876b581de4c71")),
    ((MOTOR.parent/"d655-motor-repo","518eb791ecd3e2d7a9042f6e81a4f435f077bcc2","81f3cdcd5254deff57a16b36c2bc98be3c692b87"),
     (PANEL.parent/"d655-panel-repo","596a60528775829d0c9ce25a53b974d56a5bc976","bab5b26056f92b788a27a48fee413b7208c323c7")),
)


class Stop(RuntimeError):
    pass


def require(ok,reason):
    if not ok:raise Stop(reason)


def run(*argv,timeout=30):
    return subprocess.run(argv,check=True,capture_output=True,text=True,
                          timeout=timeout).stdout.strip()


def exists(path):
    return path.exists() or path.is_symlink()


def gate():
    require(os.name=="posix" and os.getuid()==os.geteuid()==0
            and socket.gethostname()=="srv1319424" and sys.stdin.isatty()
            and sys.stdout.isatty(),"local_root_tty_required")


def root_dir(p,mode=None):
    s=p.lstat()
    require(stat.S_ISDIR(s.st_mode) and s.st_uid==0
            and not s.st_mode&0o022 and (mode is None or stat.S_IMODE(s.st_mode)==mode),
            "unsafe_root_directory")


def root_file(p,limit=65536,mode=None):
    s=p.lstat()
    require(stat.S_ISREG(s.st_mode) and s.st_uid==0 and s.st_nlink==1
            and not s.st_mode&0o022 and s.st_size<=limit
            and (mode is None or stat.S_IMODE(s.st_mode)==mode),"unsafe_root_file")
    with p.open("rb") as f:raw=f.read(limit+1)
    require(len(raw)<=limit,"root_file_too_large")
    return raw


def syncdir(path):
    fd=os.open(path,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:os.fsync(fd)
    finally:os.close(fd)


def put_once(path,raw,mode):
    root_dir(path.parent)
    if exists(path):
        require(root_file(path,len(raw),mode)==raw,"existing_file_differs")
        return
    fd,name=tempfile.mkstemp(prefix=".d654-",dir=path.parent)
    try:
        os.fchmod(fd,mode)
        with os.fdopen(fd,"wb") as f:
            f.write(raw);f.flush();os.fsync(f.fileno())
        os.link(name,path,follow_symlinks=False)
        syncdir(path.parent)
    finally:
        os.unlink(name)
    require(root_file(path,len(raw),mode)==raw,"write_readback_failed")


def check_runtime_pair():
    units=("cia-paper-research-d498.service","cia-paper-config-d498.service")
    def show(u,p):return run("/usr/bin/systemctl","show","-P",p,u)
    work=tuple(show(u,"WorkingDirectory") for u in units)
    matches=[pair for pair in RUNTIME_PAIRS if tuple(str(x[0]) for x in pair)==work]
    require(len(matches)==1,"paper_runtime_pair_not_expected")
    for u,(repo,sha,tree) in zip(units,matches[0]):
        root_dir(repo)
        pid=show(u,"MainPID")
        require(show(u,"ActiveState")=="active" and show(u,"NeedDaemonReload")=="no"
                and pid.isdecimal() and int(pid)>0
                and (Path("/proc")/pid/"cwd").resolve(strict=True)==repo
                and run("/usr/bin/git","-C",str(repo),"rev-parse","HEAD")==sha
                and run("/usr/bin/git","-C",str(repo),"rev-parse","HEAD^{tree}")==tree
                and not run("/usr/bin/git","-C",str(repo),"status","--porcelain")
                and show(u,"MainPID")==pid,"existing_paper_runtime_not_expected")
    return matches[0]


def preflight():
    for path in (Path("/opt"),Path("/etc"),SYSTEM):root_dir(path)
    pwd.getpwnam("cia-probe")
    check_runtime_pair()
    require(run("/usr/bin/systemctl","show","-P","ActiveState",
                "cia-collection-supervisor.timer")=="active","supervisor_not_active")
    listen=run("/usr/bin/ss","-lntH","sport = :8766")
    require(len(listen.splitlines())==1 and "127.0.0.1:8766" in listen.split(),
            "panel_not_exclusively_loopback")
    if exists(BASE):root_dir(BASE,0o755)
    if exists(CONFIG):root_dir(CONFIG,0o700)
    if exists(STATE):
        s=STATE.lstat()
        require(exists(CRED) and stat.S_ISDIR(s.st_mode)
                and stat.S_IMODE(s.st_mode)==0o700 and s.st_uid==pwd.getpwnam("cia-probe").pw_uid,
                "existing_outbox_without_verified_pairing")
    return {"paper_runtime_preserved":True,"panel_loopback_only":True,
            "new_service_only":True,"orders_sent":False}


def verify_repo(repo):
    root_dir(repo,0o755)
    root_dir(repo/".git")
    require(run("/usr/bin/git","-C",str(repo),"rev-parse","HEAD")==COMMIT
            and run("/usr/bin/git","-C",str(repo),"rev-parse","HEAD^{tree}")==TREE
            and not run("/usr/bin/git","-C",str(repo),"status","--porcelain","--untracked-files=all"),
            "notification_code_pin_mismatch")
    for name in run("/usr/bin/git","-C",str(repo),"ls-files").splitlines():
        p=repo/name
        require(p.is_relative_to(repo) and ".." not in Path(name).parts,"invalid_repo_path")
        s=p.lstat()
        require(stat.S_ISREG(s.st_mode) and s.st_uid==0 and not s.st_mode&0o022,
                "unsafe_tracked_file")
        for parent in p.parents:
            if parent==repo:break
            root_dir(parent)


def install_repo():
    if not exists(BASE):
        BASE.mkdir(mode=0o755);syncdir(BASE.parent)
    root_dir(BASE,0o755)
    if not exists(REPO):
        # Staging lives on the same filesystem. Failed staging is not a live
        # checkout, and does not authorize a new credential or service.
        with tempfile.TemporaryDirectory(prefix=".d654-stage-",dir=BASE) as d:
            repo=Path(d)/"repo"
            run("/usr/bin/git","init","--quiet",str(repo))
            run("/usr/bin/git","-C",str(repo),"remote","add","origin",REMOTE)
            run("/usr/bin/git","-C",str(repo),"fetch","--quiet","--depth=1","--no-tags",
                "origin",COMMIT,timeout=90)
            run("/usr/bin/git","-C",str(repo),"checkout","--quiet","--detach","FETCH_HEAD")
            verify_repo(repo)
            require(not exists(REPO),"repo_already_exists")
            os.rename(repo,REPO);syncdir(BASE)
    verify_repo(REPO)


def pair(n):
    if exists(CRED):
        root_dir(CONFIG,0o700)
        config=n.credentials(CRED)
        require(input("Pareamento existente. Digite RETOMAR para manter o mesmo canal: ").strip()
                =="RETOMAR","existing_pairing_not_confirmed")
        n.verify_private_chat(config)
        return config
    require(input("Autoriza enviar alertas PAPER ao seu chat privado do Telegram? "
                  "Digite TELEGRAM PRIVADO: ").strip()=="TELEGRAM PRIVADO","delivery_not_authorized")
    token=getpass.getpass("Token do bot exclusivo CIA (nao aparece na tela): ").strip()
    require(n.TOKEN.fullmatch(token),"invalid_bot_token")
    nonce="CIA-"+secrets.token_hex(12)
    print("Abra a conversa privada com seu bot e envie exatamente:",nonce,flush=True)
    input("Depois de enviar a mensagem, pressione Enter aqui: ")
    updates=n.request_bot({"token":token},"getUpdates",
                          {"limit":100,"timeout":0,"allowed_updates":["message"]})
    config=n.paired_chat(token,nonce,updates)
    n.verify_private_chat(config)
    if not exists(CONFIG):CONFIG.mkdir(mode=0o700);syncdir(CONFIG.parent)
    root_dir(CONFIG,0o700)
    put_once(CRED,n.encode(config),0o600)
    return config


def check_ack(n,config):
    ref=n.digest(["activation",n.channel(config)])
    code=("import json,sqlite3; from pathlib import Path;"
          "p=Path('/var/lib/cia-paper-alerts-d654/outbox.sqlite');"
          "c=sqlite3.connect(p.as_uri()+'?mode=ro',uri=True);"
          "row=c.execute('SELECT ack FROM outbox WHERE id=?',("+repr(ref)+",)).fetchone();"
          "ch=c.execute(\"SELECT v FROM meta WHERE k='channel'\").fetchone();"
          "print(json.dumps({'ack':bool(row and type(row[0]) is int and row[0]>0),"
          "'channel_match':bool(ch and ch[0]=="+repr(n.channel(config))+")}))")
    v=json.loads(run("/usr/sbin/runuser","-u","cia-probe","--","/usr/bin/python3","-I","-B","-c",code))
    require(v=={"ack":True,"channel_match":True},"provider_activation_ack_not_verified")


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--confirm-private-telegram",action="store_true",required=True)
    p.add_argument("host");p.add_argument("commit");p.add_argument("tree")
    a=p.parse_args(argv)
    try:
        gate()
        require((a.host,a.commit,a.tree)==("srv1319424",COMMIT,TREE),"wrong_release_pin")
        os.umask(0o022)
        preflight()
        install_repo()
        sys.path.insert(0,str(REPO))
        from scripts import run_paper_notifications_d654 as n
        # Before pairing, refuse any unexpected existing service or timer.
        for name in (UNIT,TIMER):
            raw=root_file(REPO/"deploy/vps"/name)
            if exists(SYSTEM/name):
                require(root_file(SYSTEM/name,len(raw),0o644)==raw,"existing_unit_differs")
        config=pair(n)
        for name in (UNIT,TIMER):
            put_once(SYSTEM/name,root_file(REPO/"deploy/vps"/name),0o644)
        run("/usr/bin/systemd-analyze","verify",str(SYSTEM/UNIT),str(SYSTEM/TIMER))
        run("/usr/bin/systemctl","daemon-reload")
        run("/usr/bin/systemctl","start",UNIT,timeout=70)
        check_ack(n,config)
        run("/usr/bin/systemctl","enable","--now",TIMER)
        require(run("/usr/bin/systemctl","is-enabled",TIMER)=="enabled"
                and run("/usr/bin/systemctl","is-active",TIMER)=="active",
                "notification_timer_not_active")
        preflight()
        receipt={"schema":"d654-private-notifications-receipt-v1","commit":COMMIT,"tree":TREE,
                 "activation_provider_ack":True,"timer_active":True,"device_receipt_verified":False,
                 "motor_restarted":False,"panel_restarted":False,"profile_modified":False,
                 "market_gets":0,"orders_sent":False}
        put_once(BASE/"receipt.json",json.dumps(receipt,sort_keys=True).encode(),0o644)
        print("D654_PRIVATE_TELEGRAM_ACTIVATION=PASS")
        print("D654_DEVICE_RECEIPT_CONFIRMATION=PENDING")
        print("D654_ORDERS_SENT=NO")
        return 0
    except (Exception, KeyboardInterrupt):
        # Deliberately avoid exception/command output containing any token.
        print("D654_ACTIVATION_NOT_CONFIRMED; preserve existing files and inspect service status locally")
        return 65


if __name__=="__main__":
    raise SystemExit(main())
