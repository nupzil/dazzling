import uuid
import logging
from litestar import Request
from typing import Callable, Optional
from litestar.datastructures import MutableScopeHeaders
from litestar.types import ASGIApp, Receive, Scope, Send, Message

from infrastructure.tracing import TraceContext

_logger = logging.getLogger(__name__)


def TraceMiddleware(app: ASGIApp, idgen: Optional[Callable[[], str | int]] = None) -> ASGIApp:
    async def handle(scope: Scope, receive: Receive, send: Send) -> None:
        request = Request(scope)
        trace_id = (
            request.headers.get("X-Trace-ID")
            or request.headers.get("X-Request-ID")
            or str(idgen() if idgen else uuid.uuid4())
        )
        _logger.info(f"\033[91mTrace-ID start: \033[0m {trace_id}")

        # 创建追踪上下文 - TraceContext 会在参数为空时自动设置一个 uuid 作为 trace_id
        async with TraceContext(trace_id) as context:

            async def send_wrapper(message: Message):
                if message["type"] == "http.response.start":
                    headers = MutableScopeHeaders.from_message(message=message)
                    headers["x-trace-id"] = context.trace_id_value
                await send(message)

            await app(scope, receive, send_wrapper)
        _logger.info(f"\033[91mTrace-ID end: \033[0m {context.trace_id_value}")

    return handle
