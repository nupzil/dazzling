import logging
import time

from .context import TraceContext
from .trace_id import get_trace_id, set_trace_id


_logger = logging.getLogger(__name__)


class Timer:
    def __init__(self):
        self.start_time = time.time()
        self.last_time = self.start_time

    def mark(self, label: str):
        now = time.time()
        elapsed = now - self.last_time
        total = now - self.start_time
        print(f"[⏱ {label}] +{elapsed:.3f}s (total: {total:.3f}s)")
        self.last_time = now


__all__ = [
    "TraceContext",
    "get_trace_id",
    "set_trace_id",
    "Timer",
]
