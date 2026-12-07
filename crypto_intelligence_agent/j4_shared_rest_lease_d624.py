"""D624 opt-in REST interlock over the existing D539 owner lock.

No new lock file and no new scheduler. Only the PAPER REST client uses
this context per GET; the existing D558 supervisor holds the very same
lease around an entire authorized batch. WS protection is independent.
"""
from contextlib import contextmanager
import os
from pathlib import Path

from .bybit_public_j1_transport import J1BybitCaptureError
from .j4_private_paper_ws_operator_d425 import _owner_file

HISTORY_LOCK=Path("/home/cia-probe/agent/d539-history.lock")


@contextmanager
def motor_rest_lease():
    import fcntl
    fd=_owner_file(HISTORY_LOCK.parent,HISTORY_LOCK.name)
    try:
        try:
            fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise J1BybitCaptureError("shared_public_rest_lease_busy") from exc
        yield
    finally:
        os.close(fd)
