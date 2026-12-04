import threading
import time

from django.db import close_old_connections
from django.db.utils import OperationalError, ProgrammingError

from utils.logs import backend_log

INTERVAL_SECONDS = 30
_started = False


def start_sweeper() -> None:
    global _started
    if _started:
        return
    _started = True
    thread = threading.Thread(
        target=_loop,
        args=(INTERVAL_SECONDS,),
        daemon=True,
        name="assistant-stale-sweeper",
    )
    thread.start()


def _loop(interval: int) -> None:
    from backend.apps.ai_assistant import api

    while True:
        time.sleep(interval)
        close_old_connections()
        try:
            api.sweep_stale_threads()
        except (OperationalError, ProgrammingError):
            pass
        except Exception:
            backend_log.exception("assistant stale sweep failed")
        finally:
            close_old_connections()
