from __future__ import annotations

import socket
import threading
import time

from dataclasses import dataclass

__all__ = ["Frame", "LatestFrameDecoder"]


@dataclass(frozen=True)
class Frame:
    seq: int
    timestamp: float
    image: object
    width: int
    height: int


def _default_codec() -> object:
    import av

    return av.CodecContext.create("h264", "r")


class LatestFrameDecoder:
    def __init__(self, video_sock: object, *, codec_factory=None, clock=time.monotonic) -> None:
        self._sock = video_sock
        self._codec_factory = codec_factory or _default_codec
        self._clock = clock
        self._cond = threading.Condition()
        self._latest: Frame | None = None
        self._seq = 0
        self._error: Exception | None = None
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self._codec: object | None = None
        self._last_size: tuple[int, int] | None = None
        self._frame_count = 0
        self._size_changes = 0

    @property
    def frame_count(self) -> int:
        with self._cond:
            return self._frame_count

    @property
    def size_changes(self) -> int:
        with self._cond:
            return self._size_changes

    @property
    def error(self) -> Exception | None:
        with self._cond:
            return self._error

    def start(self) -> None:
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def _publish(self, frame: object) -> None:
        image = frame.to_ndarray(format="bgr24")
        height, width = image.shape[:2]
        timestamp = self._clock()
        with self._cond:
            if self._last_size is not None and self._last_size != (width, height):
                self._size_changes += 1
            self._last_size = (width, height)
            self._seq += 1
            self._latest = Frame(self._seq, timestamp, image, int(width), int(height))
            self._frame_count += 1
            self._cond.notify_all()

    def _run(self) -> None:
        try:
            self._codec = self._codec_factory()
            while not self._stop.is_set():
                chunk = self._sock.recv(262144)
                if not chunk:
                    raise RuntimeError("视频流已断开")
                try:
                    packets = self._codec.parse(chunk)
                    decoded: list[object] = []
                    for packet in packets:
                        decoded.extend(self._codec.decode(packet))
                    for frame in decoded:
                        self._publish(frame)
                except Exception:
                    if self._stop.is_set():
                        break
                    self._codec = self._codec_factory()
                    self._last_size = None
        except Exception as exc:
            if not self._stop.is_set():
                with self._cond:
                    self._error = exc
                    self._cond.notify_all()

    def peek(self) -> Frame | None:
        with self._cond:
            return self._latest

    def wait_latest(self, *, since_ts: float | None = None, timeout: float | None = None) -> Frame:
        deadline = None if timeout is None else time.monotonic() + float(timeout)
        with self._cond:
            while True:
                if self._stop.is_set():
                    raise RuntimeError("视频流已停止")
                if self._error is not None:
                    raise RuntimeError(str(self._error))
                if self._latest is not None and (
                    since_ts is None or self._latest.timestamp > since_ts
                ):
                    return self._latest
                if deadline is not None:
                    remaining = deadline - time.monotonic()
                    if remaining <= 0:
                        raise TimeoutError("等待新帧超时")
                else:
                    remaining = None
                self._cond.wait(remaining)

    def stop(self) -> None:
        self._stop.set()
        with self._cond:
            self._cond.notify_all()
        try:
            shutdown = getattr(self._sock, "shutdown", None)
            if shutdown is not None:
                shutdown(socket.SHUT_RDWR)
        except OSError:
            pass  # silent-except
        if self._thread is not None:
            self._thread.join(timeout=2)
