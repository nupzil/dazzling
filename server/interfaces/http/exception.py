import logging
from litestar import Request
from pydantic import ValidationError
from litestar.response import Response
from litestar.status_codes import HTTP_404_NOT_FOUND
from litestar.exceptions import ValidationException, HTTPException, MethodNotAllowedException

from infrastructure.tracing import get_trace_id
from interfaces.http.responses import ErrorResponse
from infrastructure.config import ConfigManager
from shared.exceptions import BaseAppError, InternalServerError, InvalidArgumentError, NotFoundError, BadRequestError

_logger = logging.getLogger(__name__)


def exception_handler_factory(config_manager: ConfigManager):
    def handler(request: Request, exc: Exception):
        if isinstance(exc, BaseAppError):
            error = exc
        elif isinstance(exc, HTTPException) and exc.status_code == HTTP_404_NOT_FOUND:
            error = NotFoundError(message=f"Router not found: {request.url.path}")
        elif isinstance(exc, (ValidationException, ValidationError)):
            error = InvalidArgumentError.wrap(exc, message="请求参数错误")
        elif isinstance(exc, MethodNotAllowedException):
            error = BadRequestError.wrap(exc, message="错误的方法调用")
        else:
            error = InternalServerError.wrap(exc, message="服务器内部错误")
            _logger.exception("unknown error", exc_info=exc)

        status_code = error.http_status
        result = ErrorResponse(code=error.code, message=error.message, details=error.to_dict())

        # 生产环境不响应具体错误信息
        # if not config_manager.get_config().is_debug:
        #     result.details = {
        #         "message": "Please contact support with this trace-id if the problem persists."
        #     }

        result.details["trace-id"] = get_trace_id() or ""
        return Response(status_code=status_code, content=result.model_dump())

    return handler
