import contextvars
import uuid
from typing import Optional
from .trace_id import set_trace_id, reset_trace_id


# 追踪上下文管理器
class TraceContext:
    token: Optional[contextvars.Token] = None

    def __init__(self, trace_id: Optional[str] = None):
        self.trace_id_value = trace_id or str(uuid.uuid4())

    async def __aenter__(self):
        self.token = set_trace_id(self.trace_id_value)
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.token is not None:
            reset_trace_id(self.token)

    def __enter__(self):
        self.token = set_trace_id(self.trace_id_value)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.token is not None:
            reset_trace_id(self.token)
