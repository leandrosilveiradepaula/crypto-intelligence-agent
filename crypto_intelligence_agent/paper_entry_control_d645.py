"""Owner-only adapter for the existing durable local PAPER opening pause.

No new ledger, strategy, account credentials, exchange calls or order
submission. The HTTP writer is a separate explicit administrative opt-in.
"""
from __future__ import annotations

from contextlib import closing, contextmanager
import os
from pathlib import Path
import sqlite3
import stat

from .j4_private_paper_ws_operator_d425 import _private_directory, _owner_file
from .market_data import DataValidationError
from .paper_open_health import _verify_locked_order_schema
from .paper_operator_kill_switch import _read_locked, _transition_locked
from .paper_order_store import _TABLES, _VERSION
from .paper_position_inspection import _read_database

SCHEMA = "d645-paper-entry-control-v1"
JOURNAL = "paper-orders.sqlite"


@contextmanager
def _existing_journal(directory):
    home = _private_directory(directory)
    if os.getuid() != os.geteuid() or home.resolve(strict=True) != home:
        raise DataValidationError("D645 ordinary owner directory required")
    path = home / JOURNAL
    fd = _owner_file(home, JOURNAL)
    try:
        original = os.fstat(fd)

        def verify():
            current = path.lstat()
            if ((current.st_dev, current.st_ino) != (original.st_dev, original.st_ino)
                    or not stat.S_ISREG(current.st_mode)
                    or current.st_uid != os.geteuid()
                    or stat.S_IMODE(current.st_mode) != 0o600
                    or current.st_nlink != 1
                    or home.resolve(strict=True) != home):
                raise DataValidationError("D645 journal identity changed")
        verify()
        yield path, verify
    finally:
        os.close(fd)


def _report(state, enabled):
    if type(enabled) is not bool:
        raise DataValidationError("D645 explicit control mode required")
    return {
        "schema_version": SCHEMA,
        "paused": state.active,
        "sequence": state.sequence,
        "changed_at_ms": state.changed_at_ms,
        "last_action": state.last_action,
        "mutation_enabled": enabled,
        "paper_only": True,
        "orders_sent": False,
        "live_trading_authorized": False,
    }


def read_entry_control(directory, *, enabled=False):
    """Read the real switch, never create a database or use an assumed value."""
    with _existing_journal(directory) as (path, verify):
        with _read_database(path, _TABLES, "paper_order_meta", _VERSION) as db:
            state = _read_locked(db)
        verify()
    return _report(state, enabled)


def change_entry_control(directory, *, request, enabled, now_ms):
    """CAS on the existing AUTO2 metadata inside the motor's write lock."""
    if (enabled is not True or type(request) is not dict
            or set(request) != {"action", "expected_sequence", "confirm"}
            or request["action"] not in ("pause", "resume")
            or request["confirm"] is not True
            or type(request["expected_sequence"]) is not int
            or not 0 <= request["expected_sequence"] < 1_000_000_000):
        raise DataValidationError("D645 explicitly confirmed PAPER transition required")
    with _existing_journal(directory) as (path, verify):
        # mode=rw refuses an absent journal. Do NOT invoke the ordinary
        # journal constructor, which can initialize a new database.
        with closing(sqlite3.connect(path.as_uri() + "?mode=rw", uri=True, timeout=5)) as db:
            db.row_factory = sqlite3.Row
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("BEGIN IMMEDIATE")
            try:
                verify()
                _verify_locked_order_schema(db)
                state = _transition_locked(
                    db, pause=request["action"] == "pause",
                    expected_sequence=request["expected_sequence"],
                    changed_at_ms=now_ms, acknowledge_resume=True,
                )
                verify()
                db.commit()
            except BaseException:
                db.rollback()
                raise
    return _report(state, True)
