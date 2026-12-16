from __future__ import annotations

import atexit
import os
import threading
import time

from .scrcpy.session import ScreenSession

__all__ = [
    "SessionRegistry",
    "enabled",
    "ready",
    "stop",
    "warm",
]

IDLE_TIMEOUT_S = 300.0
RETRY_INTERVAL_S = 30.0
SWEEPER_INTERVAL_S = 5.0
_DISABLED_VALUES = {"0", "false", "off", "no", "disabled"}


def enabled() -> bool:
    raw = os.environ.get("AA_SCREEN_STREAM")
    if raw is None:
        return True
    return raw.strip().lower() not in _DISABLED_VALUES


class _Slot:
    __slots__ = ("lock", "session", "last_used", "failed_until", "warming", "closed")

    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.session = None
        self.last_used = 0.0
        self.failed_until = 0.0
        self.warming = False
        self.closed = False


class SessionRegistry:
    def __init__(
        self,
        *,
        session_factory=ScreenSession,
        clock=time.monotonic,
        idle_timeout_s: float = IDLE_TIMEOUT_S,
        retry_interval_s: float = RETRY_INTERVAL_S,
        sweeper_interval_s: float | None = SWEEPER_INTERVAL_S,
    ) -> None:
        self._session_factory = session_factory
        self._clock = clock
        self._idle_timeout_s = float(idle_timeout_s)
        self._retry_interval_s = float(retry_interval_s)
        self._sweeper_interval_s = sweeper_interval_s
        self._slots: dict[str, _Slot] = {}
        self._guard = threading.Lock()
        self._stop_sweeper = threading.Event()
        self._sweeper: threading.Thread | None = None

    def _slot(self, serial: str) -> _Slot:
        with self._guard:
            slot = self._slots.get(serial)
            if slot is None:
                slot = _Slot()
                self._slots[serial] = slot
                self._ensure_sweeper()
            return slot

    def _ensure_sweeper(self) -> None:
        if self._sweeper_interval_s is None:
            return
        if self._sweeper is not None and self._sweeper.is_alive():
            return
        self._sweeper = threading.Thread(target=self._sweeper_loop, daemon=True)
        self._sweeper.start()

    def _sweeper_loop(self) -> None:
        interval = float(self._sweeper_interval_s or 5.0)
        while not self._stop_sweeper.wait(interval):
            try:
                self.sweep()
            except Exception:
                pass  # silent-except

    def _schedule_warm_locked(self, serial: str, slot: _Slot) -> None:
        if slot.warming or slot.closed:
            return
        slot.warming = True
        threading.Thread(
            target=self._warm_target,
            args=(serial, slot),
            daemon=True,
            name=f"screen-stream-{serial}",
        ).start()

    def _warm_target(self, serial: str, slot: _Slot) -> None:
        try:
            self._ensure_started(serial, slot)
        finally:
            with slot.lock:
                slot.warming = False

    def _ensure_started(self, serial: str, slot: _Slot):
        if not enabled():
            return None
        old = None
        with slot.lock:
            if slot.closed:
                return None
            session = slot.session
            if session is not None and session.is_ready():
                slot.last_used = self._clock()
                return session
            if session is not None:
                old = session
                slot.session = None
            retry_blocked = self._clock() < slot.failed_until
        if old is not None:
            try:
                old.stop()
            except Exception:
                pass  # silent-except
        if retry_blocked:
            return None
        session = self._session_factory(serial)
        try:
            session.start()
        except Exception:
            with slot.lock:
                slot.failed_until = self._clock() + self._retry_interval_s
                slot.session = None
            try:
                session.stop()
            except Exception:
                pass  # silent-except
            return None
        with slot.lock:
            if slot.closed:
                try:
                    session.stop()
                except Exception:
                    pass  # silent-except
                return None
            slot.session = session
            slot.last_used = self._clock()
            slot.failed_until = 0.0
            return session

    def ready(self, serial: str):
        clean = str(serial or "").strip()
        if not clean or not enabled():
            return None
        slot = self._slot(clean)
        with slot.lock:
            session = slot.session
            if session is not None and session.is_ready():
                slot.last_used = self._clock()
                return session
            if session is not None:
                slot.session = None
                try:
                    session.stop()
                except Exception:
                    pass  # silent-except
            if self._clock() < slot.failed_until:
                return None
            self._schedule_warm_locked(clean, slot)
            return None

    def warm(self, serial: str) -> None:
        clean = str(serial or "").strip()
        if not clean or not enabled():
            return
        slot = self._slot(clean)
        with slot.lock:
            session = slot.session
            if session is not None and session.is_ready():
                slot.last_used = self._clock()
                return
            if self._clock() < slot.failed_until:
                return
            self._schedule_warm_locked(clean, slot)

    def stop(self, serial: str) -> None:
        clean = str(serial or "").strip()
        with self._guard:
            slot = self._slots.pop(clean, None)
        if slot is None:
            return
        slot.closed = True
        with slot.lock:
            session = slot.session
            slot.session = None
            if session is not None:
                try:
                    session.stop()
                except Exception:
                    pass  # silent-except

    def sweep(self) -> None:
        now = self._clock()
        with self._guard:
            items = list(self._slots.items())
        for serial, slot in items:
            if not slot.lock.acquire(blocking=False):
                continue
            try:
                session = slot.session
                if session is None or now - slot.last_used < self._idle_timeout_s:
                    continue
                slot.session = None
                slot.closed = True
                with self._guard:
                    self._slots.pop(serial, None)
                try:
                    session.stop()
                except Exception:
                    pass  # silent-except
            finally:
                slot.lock.release()

    def shutdown(self) -> None:
        self._stop_sweeper.set()
        with self._guard:
            items = list(self._slots.items())
            self._slots.clear()
        for _serial, slot in items:
            slot.closed = True
            with slot.lock:
                session = slot.session
                slot.session = None
                if session is not None:
                    try:
                        session.stop()
                    except Exception:
                        pass  # silent-except


_REGISTRY = SessionRegistry()
_ATEXIT_REGISTERED = False


def _registry() -> SessionRegistry:
    global _ATEXIT_REGISTERED
    if not _ATEXIT_REGISTERED:
        atexit.register(_REGISTRY.shutdown)
        _ATEXIT_REGISTERED = True
    return _REGISTRY


def ready(serial: str):
    return _registry().ready(serial)


def warm(serial: str) -> None:
    _registry().warm(serial)


def stop(serial: str) -> None:
    _registry().stop(serial)
