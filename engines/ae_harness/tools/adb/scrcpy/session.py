from __future__ import annotations

import threading
import time

from dataclasses import dataclass

from .decoder import LatestFrameDecoder
from .protocol import (
    ACTION_DOWN,
    ACTION_MOVE,
    ACTION_UP,
    DEFAULT_TOUCH_HOLD_S,
    KEY_ACTION_DOWN,
    KEY_ACTION_UP,
    keycode_message,
    touch_message,
)
from .server import ScrcpyServer

__all__ = [
    "CHANGE_HEIGHT",
    "CHANGE_MEAN_THRESHOLD",
    "CHANGE_PIXEL_DELTA",
    "CHANGE_PIXEL_RATIO",
    "CHANGE_WIDTH",
    "SETTLE_WINDOW_S",
    "WAIT_TIMEOUT_S",
    "Capture",
    "ScreenSession",
]

WAIT_TIMEOUT_S = 1.5
SETTLE_WINDOW_S = 0.12
CHANGE_WIDTH = 96
CHANGE_HEIGHT = 192
CHANGE_MEAN_THRESHOLD = 1.5
CHANGE_PIXEL_DELTA = 12
CHANGE_PIXEL_RATIO = 0.0008


@dataclass(frozen=True)
class Capture:
    seq: int
    timestamp: float
    image: object
    width: int
    height: int
    fresh: bool
    settled: bool
    frame_age_ms: int


class ScreenSession:
    def __init__(
        self,
        serial: str,
        *,
        server_factory=None,
        decoder_factory=None,
        clock=time.monotonic,
        sleep_func=time.sleep,
    ) -> None:
        self.serial = serial
        self._server_factory = server_factory or ScrcpyServer
        self._decoder_factory = decoder_factory or LatestFrameDecoder
        self._clock = clock
        self._sleep = sleep_func
        self._state_lock = threading.Lock()
        self._action_lock = threading.Lock()
        self._encode_lock = threading.Lock()
        self._server = None
        self._decoder = None
        self._started = False
        self._pending_action = False
        self._action_ts = 0.0
        self._action_reference = None
        self._jpeg_cache_key = None
        self._jpeg_cache = None

    def start(self) -> None:
        if self._started:
            return
        server = self._server_factory(self.serial)
        try:
            video_sock, _control_sock = server.start()
        except Exception:
            try:
                server.stop()
            except Exception:
                pass  # silent-except
            raise
        decoder = self._decoder_factory(video_sock)
        self._server = server
        self._decoder = decoder
        decoder.start()
        try:
            decoder.wait_latest(timeout=8.0)
        except Exception:
            self.stop()
            raise
        self._started = True

    def stop(self) -> None:
        decoder = self._decoder
        server = self._server
        self._decoder = None
        self._server = None
        self._started = False
        if decoder is not None:
            try:
                decoder.stop()
            except Exception:
                pass  # silent-except
        if server is not None:
            try:
                server.stop()
            except Exception:
                pass  # silent-except
        with self._state_lock:
            self._pending_action = False
            self._action_reference = None
        with self._encode_lock:
            self._jpeg_cache_key = None
            self._jpeg_cache = None

    def is_ready(self) -> bool:
        if not self._started or self._decoder is None:
            return False
        if self._decoder.error is not None:
            return False
        return self._decoder.peek() is not None

    def _latest_frame(self):
        decoder = self._decoder
        if decoder is None:
            raise RuntimeError("屏幕流未启动")
        error = decoder.error
        if error is not None:
            raise RuntimeError(str(error))
        frame = decoder.peek()
        if frame is None:
            raise RuntimeError("屏幕流暂无画面")
        return frame

    def current_image(self):
        decoder = self._decoder
        if decoder is None or decoder.error is not None:
            return None
        frame = decoder.peek()
        return frame.image if frame is not None else None

    def _control_socket(self):
        server = self._server
        sock = getattr(server, "control_sock", None)
        if sock is None:
            raise RuntimeError("控制通道不可用")
        return sock

    def _send_touch(self, action: int, x: int, y: int, width: int, height: int) -> None:
        self._control_socket().sendall(touch_message(action, x, y, width, height))

    def _send_key(self, action: int, keycode: int) -> None:
        self._control_socket().sendall(keycode_message(action, keycode))

    @staticmethod
    def _point(frame, nx: float, ny: float) -> tuple[int, int]:
        if not (0.0 <= nx <= 1.0 and 0.0 <= ny <= 1.0):
            raise ValueError(f"归一化坐标必须在 0~1：nx={nx}, ny={ny}")
        return (
            round(float(nx) * (frame.width - 1)),
            round(float(ny) * (frame.height - 1)),
        )

    def _perform_tap(self, frame, nx: float, ny: float, hold_s: float) -> None:
        x, y = self._point(frame, nx, ny)
        self._send_touch(ACTION_DOWN, x, y, frame.width, frame.height)
        try:
            self._sleep(hold_s)
        finally:
            self._send_touch(ACTION_UP, x, y, frame.width, frame.height)

    def _perform_swipe(
        self,
        frame,
        nx1: float,
        ny1: float,
        nx2: float,
        ny2: float,
        duration_s: float,
    ) -> None:
        x1, y1 = self._point(frame, nx1, ny1)
        x2, y2 = self._point(frame, nx2, ny2)
        steps = max(2, min(10, int(max(duration_s * 1000.0, 100.0) / 20)))
        self._send_touch(ACTION_DOWN, x1, y1, frame.width, frame.height)
        try:
            for index in range(1, steps + 1):
                self._sleep(duration_s / steps)
                ratio = index / steps
                x = round(x1 + (x2 - x1) * ratio)
                y = round(y1 + (y2 - y1) * ratio)
                self._send_touch(ACTION_MOVE, x, y, frame.width, frame.height)
        finally:
            self._send_touch(ACTION_UP, x2, y2, frame.width, frame.height)

    def tap(self, nx: float, ny: float) -> None:
        with self._action_lock:
            frame = self._latest_frame()
            reference = frame.image
            self._perform_tap(frame, nx, ny, DEFAULT_TOUCH_HOLD_S)
            self.note_action(reference, self._clock())

    def long_press(self, nx: float, ny: float, duration_s: float) -> None:
        with self._action_lock:
            frame = self._latest_frame()
            reference = frame.image
            self._perform_tap(frame, nx, ny, max(0.0, float(duration_s)))
            self.note_action(reference, self._clock())

    def swipe(
        self,
        nx1: float,
        ny1: float,
        nx2: float,
        ny2: float,
        duration_s: float,
    ) -> None:
        with self._action_lock:
            frame = self._latest_frame()
            reference = frame.image
            self._perform_swipe(
                frame,
                nx1,
                ny1,
                nx2,
                ny2,
                max(0.0, float(duration_s)),
            )
            self.note_action(reference, self._clock())

    def press_key(self, keycode: int) -> None:
        with self._action_lock:
            frame = self._latest_frame()
            reference = frame.image
            code = int(keycode)
            self._send_key(KEY_ACTION_DOWN, code)
            try:
                self._sleep(DEFAULT_TOUCH_HOLD_S)
            finally:
                self._send_key(KEY_ACTION_UP, code)
            self.note_action(reference, self._clock())

    def note_action(self, reference_image, completed_ts: float | None = None) -> None:
        timestamp = self._clock() if completed_ts is None else float(completed_ts)
        with self._state_lock:
            self._pending_action = True
            self._action_ts = timestamp
            self._action_reference = reference_image

    def _capture_from_frame(self, frame, *, fresh: bool, settled: bool) -> Capture:
        age_ms = max(0, int((self._clock() - frame.timestamp) * 1000))
        return Capture(
            frame.seq,
            frame.timestamp,
            frame.image,
            frame.width,
            frame.height,
            fresh,
            settled,
            age_ms,
        )

    def capture_immediate(self) -> Capture:
        frame = self._latest_frame()
        return self._capture_from_frame(frame, fresh=True, settled=True)

    @staticmethod
    def _frame_changed(first, second) -> bool:
        import cv2
        import numpy as np

        def small(image):
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            return cv2.resize(
                gray,
                (CHANGE_WIDTH, CHANGE_HEIGHT),
                interpolation=cv2.INTER_AREA,
            )

        diff = cv2.absdiff(small(first), small(second))
        mean = float(diff.mean())
        ratio = float(np.count_nonzero(diff > CHANGE_PIXEL_DELTA)) / float(diff.size)
        return mean > CHANGE_MEAN_THRESHOLD or ratio > CHANGE_PIXEL_RATIO

    def _capture_after(
        self,
        action_ts: float,
        reference,
        timeout: float,
        settle_s: float,
    ) -> Capture:
        decoder = self._decoder
        if decoder is None:
            raise RuntimeError("屏幕流未启动")
        deadline = self._clock() + float(timeout)
        cursor_ts = float(action_ts)
        changed = None
        while True:
            remaining = deadline - self._clock()
            if remaining <= 0:
                break
            try:
                frame = decoder.wait_latest(since_ts=cursor_ts, timeout=remaining)
            except TimeoutError:
                break  # silent-except
            cursor_ts = frame.timestamp
            if reference is None or self._frame_changed(reference, frame.image):
                changed = frame
                break
        if changed is None:
            latest = decoder.peek()
            if latest is None:
                raise RuntimeError("屏幕流暂无画面")
            return self._capture_from_frame(
                latest,
                fresh=latest.timestamp > action_ts,
                settled=False,
            )
        current = changed
        last_change = self._clock()
        settled = False
        while True:
            now = self._clock()
            if now - last_change >= settle_s:
                settled = True
                break
            remaining_total = deadline - now
            if remaining_total <= 0:
                break
            wait_for = min(remaining_total, settle_s - (now - last_change))
            try:
                frame = decoder.wait_latest(
                    since_ts=current.timestamp,
                    timeout=max(wait_for, 0.001),
                )
            except TimeoutError:
                if self._clock() - last_change >= settle_s:
                    settled = True
                    break
                if self._clock() >= deadline:
                    break
                continue
            if self._frame_changed(current.image, frame.image):
                last_change = self._clock()
            current = frame
        return self._capture_from_frame(
            current,
            fresh=current.timestamp > action_ts,
            settled=settled,
        )

    def _capture_since(self, since_ts: float, timeout: float) -> Capture:
        decoder = self._decoder
        if decoder is None:
            raise RuntimeError("屏幕流未启动")
        try:
            frame = decoder.wait_latest(since_ts=float(since_ts), timeout=float(timeout))
        except TimeoutError as exc:
            latest = decoder.peek()
            if latest is None:
                raise RuntimeError("屏幕流暂无画面") from exc
            return self._capture_from_frame(latest, fresh=False, settled=False)
        return self._capture_from_frame(frame, fresh=True, settled=True)

    def capture(
        self,
        *,
        wait_action: bool = True,
        after_ts: float | None = None,
        timeout: float = WAIT_TIMEOUT_S,
        settle_s: float = SETTLE_WINDOW_S,
    ) -> Capture:
        if after_ts is not None:
            with self._state_lock:
                self._pending_action = False
                self._action_reference = None
            return self._capture_since(float(after_ts), timeout)
        if not wait_action:
            return self.capture_immediate()
        with self._state_lock:
            pending = self._pending_action
            action_ts = self._action_ts
            reference = self._action_reference
            self._pending_action = False
            self._action_reference = None
        if not pending:
            return self.capture_immediate()
        return self._capture_after(action_ts, reference, timeout, settle_s)

    def jpeg_bytes(self, capture: Capture, quality: int = 85) -> bytes:
        key = (capture.seq, capture.timestamp, int(quality))
        with self._encode_lock:
            if self._jpeg_cache_key == key and self._jpeg_cache is not None:
                return self._jpeg_cache
            import cv2

            ok, buffer = cv2.imencode(
                ".jpg",
                capture.image,
                [cv2.IMWRITE_JPEG_QUALITY, int(quality)],
            )
            if not ok:
                raise RuntimeError("JPEG 编码失败")
            data = buffer.tobytes()
            self._jpeg_cache_key = key
            self._jpeg_cache = data
            return data
