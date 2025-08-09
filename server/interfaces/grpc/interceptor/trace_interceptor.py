import uuid
import asyncio
import logging
from types import SimpleNamespace
from typing import Callable, Optional

from grpc import RpcMethodHandler
from grpc.aio import ServerInterceptor

from infrastructure.tracing import set_trace_id

_logger = logging.getLogger(__name__)


class TraceInterceptor(ServerInterceptor):
    def __init__(self, idgen: Optional[Callable[[], str | int]] = None):
        self.idgen = idgen or uuid.uuid4

    async def intercept_service(self, continuation, handler_call_details):
        handler: RpcMethodHandler = await continuation(handler_call_details)
        if handler is None:
            return None

        if handler.unary_unary:
            original_handler = handler.unary_unary

            async def new_unary_unary(request, context):
                md = context.invocation_metadata()
                trace_id = None
                for key, value in md:
                    if key == "trace-id":
                        trace_id = value
                        break

                trace_id = trace_id or str(self.idgen())

                # 设置到 contextvars 中
                set_trace_id(trace_id)

                _logger.info(f"\033[91mgRPC Trace-ID start: \033[0m {trace_id}")

                result = original_handler(request, context)
                if asyncio.iscoroutine(result):
                    response = await result
                else:
                    response = result

                # 写回到响应中
                context.set_trailing_metadata([("trace-id", trace_id)])

                _logger.info(f"\033[91mgRPC Trace-ID   end: \033[0m {trace_id}")
                return response

            return SimpleNamespace(
                unary_unary=new_unary_unary,
                unary_stream=handler.unary_stream,
                stream_unary=handler.stream_unary,
                stream_stream=handler.stream_stream,
                request_streaming=handler.request_streaming,
                response_streaming=handler.response_streaming,
                request_deserializer=handler.request_deserializer,
                response_serializer=handler.response_serializer,
            )

        return handler
