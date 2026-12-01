"""Cooperative stop for the existing PAPER-only public observer.

No signal delivery, order cancellation, broker call, forced thread kill or
financial action here. Complete an action already in progress and stop at
the next existing bounded transport/action boundary.
"""
from .market_data import DataValidationError


class PaperStopRequested(Exception):
    """Owner requested an intentional stop at a safe action boundary."""


def paper_stop_requested(callback):
    if callback is None:
        return False
    if not callable(callback):
        raise DataValidationError("D575 stop callback must be callable")
    value = callback()
    if type(value) is not bool:
        raise DataValidationError("D575 stop callback must return a bool")
    return value


def check_paper_stop(callback):
    if paper_stop_requested(callback):
        raise PaperStopRequested("D575 owner requested cooperative stop")
