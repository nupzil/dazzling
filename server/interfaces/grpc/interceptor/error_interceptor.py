import asyncio
import logging
from grpc import StatusCode
from types import SimpleNamespace
from grpc_status import rpc_status
from grpc import RpcMethodHandler
from google.rpc import status_pb2
from pydantic import ValidationError
from grpc.aio import ServerInterceptor
from google.protobuf import any_pb2, struct_pb2
from google.protobuf.json_format import ParseDict

from shared.exceptions import BaseAppError, InvalidArgumentError, InternalServerError

_logger = logging.getLogger(__name__)


class ErrorInterceptor(ServerInterceptor):
    async def intercept_service(self, continuation, handler_call_details):
        handler: RpcMethodHandler = await continuation(handler_call_details)
        if handler is None:
            return None

        if handler.unary_unary:
            original_handler = handler.unary_unary

            async def new_unary_unary(request, context):
                try:
                    result = original_handler(request, context)
                    if asyncio.iscoroutine(result):
                        response = await result
                    else:
                        response = result
                    return response
                except Exception as exc:

                    if isinstance(exc, BaseAppError):
                        error = exc
                        grpc_status_code = (
                            exc.code
                            if hasattr(exc, "code") and isinstance(exc.code, StatusCode)
                            else StatusCode.UNKNOWN
                        )
                    elif isinstance(exc, ValidationError):
                        error = InvalidArgumentError.wrap(exc, message="请求参数错误")
                        grpc_status_code = StatusCode.INVALID_ARGUMENT
                    else:
                        error = InternalServerError.wrap(exc, message="服务器内部错误")
                        grpc_status_code = StatusCode.INTERNAL
                        _logger.exception("grpc unknown error", exc_info=exc)

                    _logger.error(f"grpc error {error.to_dict()}")

                    # 构造 grpc 错误详情
                    details = struct_pb2.Struct()
                    ParseDict(error.to_dict().get("details", {}), details)

                    details_any = any_pb2.Any()
                    details_any.Pack(details)

                    await context.abort_with_status(
                        rpc_status.to_status(
                            status_pb2.Status(
                                code=grpc_status_code.value[0], message=error.message, details=[details_any]
                            )
                        )
                    )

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
