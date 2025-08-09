import contextvars

from typing import Optional

_trace_id_var = contextvars.ContextVar("trace_id", default=None)


def get_trace_id() -> Optional[str]:
    return _trace_id_var.get()


def set_trace_id(value: str) -> contextvars.Token:
    return _trace_id_var.set(value)


def reset_trace_id(token: contextvars.Token) -> None:
    _trace_id_var.reset(token)
