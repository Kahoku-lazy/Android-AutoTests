from __future__ import annotations

import socket
import subprocess
import time

from pathlib import Path

from ..core import adb_binary, run_adb
from .protocol import SCRCPY_VERSION

__all__ = ["ScrcpyServer"]

REMOTE_JAR = "/data/local/tmp/scrcpy-server.jar"
SERVER_JAR = Path(__file__).resolve().parent / "scrcpy-server-v5.1.jar"
SERVER_START_TIMEOUT_S = 8.0
SOCKET_CONNECT_TIMEOUT_S = 8.0


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        probe.bind(("127.0.0.1", 0))
        return int(probe.getsockname()[1])


class ScrcpyServer:
    def __init__(
        self,
        serial: str,
        *,
        jar_path: Path | str | None = None,
        max_size: int = 1024,
        max_fps: int = 30,
        video_bit_rate: int = 8_000_000,
        start_timeout_s: float = SERVER_START_TIMEOUT_S,
        connect_timeout_s: float = SOCKET_CONNECT_TIMEOUT_S,
    ) -> None:
        self.serial = serial
        self.jar_path = Path(jar_path) if jar_path is not None else SERVER_JAR
        self.max_size = int(max_size)
        self.max_fps = int(max_fps)
        self.video_bit_rate = int(video_bit_rate)
        self.start_timeout_s = float(start_timeout_s)
        self.connect_timeout_s = float(connect_timeout_s)
        self.port: int | None = None
        self.proc: subprocess.Popen | None = None
        self.video_sock: socket.socket | None = None
        self.control_sock: socket.socket | None = None
        self._forwarded = False

    def _command(self) -> list[str]:
        return [
            adb_binary(),
            "-s",
            self.serial,
            "shell",
            f"CLASSPATH={REMOTE_JAR}",
            "app_process",
            "/",
            "com.genymobile.scrcpy.Server",
            SCRCPY_VERSION,
            "tunnel_forward=true",
            "audio=false",
            "control=true",
            "raw_stream=true",
            f"max_size={self.max_size}",
            f"max_fps={self.max_fps}",
            f"video_bit_rate={self.video_bit_rate}",
            "video_codec=h264",
        ]

    def _wait_server_ready(self) -> None:
        deadline = time.monotonic() + self.start_timeout_s
        while True:
            if self.proc is not None and self.proc.poll() is not None:
                raise RuntimeError("scrcpy server 启动失败")
            sockets = run_adb(["shell", "cat", "/proc/net/unix"], serial=self.serial, timeout=10)
            if "scrcpy" in sockets:
                return
            if time.monotonic() >= deadline:
                raise RuntimeError("scrcpy server socket 未就绪")
            time.sleep(0.05)

    def _connect(self) -> socket.socket:
        deadline = time.monotonic() + self.connect_timeout_s
        last_error: OSError | None = None
        while True:
            if self.proc is not None and self.proc.poll() is not None:
                raise RuntimeError("scrcpy server 启动失败")
            try:
                return socket.create_connection(("127.0.0.1", self.port), timeout=0.5)
            except OSError as exc:
                last_error = exc
            if time.monotonic() >= deadline:
                raise RuntimeError("连接 scrcpy socket 超时") from last_error
            time.sleep(0.05)

    def start(self) -> tuple[socket.socket, socket.socket]:
        try:
            if not self.jar_path.is_file():
                raise RuntimeError(f"缺少 scrcpy server 资源：{self.jar_path}")
            run_adb(["push", str(self.jar_path), REMOTE_JAR], serial=self.serial, timeout=60)
            self.port = _free_port()
            run_adb(
                ["forward", f"tcp:{self.port}", "localabstract:scrcpy"],
                serial=self.serial,
                timeout=15,
            )
            self._forwarded = True
            self.proc = subprocess.Popen(
                self._command(),
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            self._wait_server_ready()
            self.video_sock = self._connect()
            self.control_sock = self._connect()
            for sock in (self.video_sock, self.control_sock):
                sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            self.video_sock.settimeout(None)
            self.control_sock.settimeout(2.0)
            return self.video_sock, self.control_sock
        except Exception:
            self.stop()
            raise

    def is_alive(self) -> bool:
        return (
            self.proc is not None
            and self.proc.poll() is None
            and self.video_sock is not None
            and self.control_sock is not None
        )

    def stop(self) -> None:
        for sock in (self.control_sock, self.video_sock):
            if sock is None:
                continue
            try:
                sock.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass  # silent-except
            try:
                sock.close()
            except OSError:
                pass  # silent-except
        self.control_sock = None
        self.video_sock = None
        if self.proc is not None:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                self.proc.kill()
                try:
                    self.proc.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    pass  # silent-except
            self.proc = None
        if self.port is not None and self._forwarded:
            try:
                run_adb(
                    ["forward", "--remove", f"tcp:{self.port}"],
                    serial=self.serial,
                    timeout=10,
                )
            except Exception:
                pass  # silent-except
        self._forwarded = False
        self.port = None
