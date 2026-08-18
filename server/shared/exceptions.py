import json
from typing import Type, Dict, Optional, Any, TypeVar


class BaseAppError(Exception):
    _registry: Dict[str, Type["BaseAppError"]] = {}

    code: str = "Unknown"
    http_status: int = 500

    def __init__(self, message: str, *, details: Optional[Dict[str, Any]] = None, cause: Optional[Exception] = None):
        if type(self) is BaseAppError:
            raise TypeError("BaseAppError should not be instantiated directly")
        self.cause = cause
        self.message = message
        self.details = details or {}
        super().__init__(message)

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        code = getattr(cls, "code", None)
        if not code:
            raise ValueError(f"{cls.__name__} must define a unique `code` string.")

        if code.upper() in cls._registry:
            raise ValueError(f"Duplicate error code detected: {code}")

        cls._registry[code.upper()] = cls

    def to_dict(self) -> dict:
        result: Dict[str, Any] = {
            "code": self.code,
            "message": self.message,
            "details": self.details.copy(),
        }
        if self.cause and "cause" not in result["details"]:
            if self.cause:
                if isinstance(self.cause, BaseAppError):
                    result["details"]["cause"] = self.cause.to_dict()
                else:
                    result["details"]["cause"] = f"{type(self.cause).__name__}: {str(self.cause)}"
        return result

    def __str__(self):
        return json.dumps(self.to_dict(), ensure_ascii=False)

    @classmethod
    def all_errors(cls) -> dict:
        return dict(cls._registry)

    @classmethod
    def wrap(cls, cause: Exception, *, message: Optional[str] = None, details: Optional[dict] = None) -> "BaseAppError":
        details = details.copy() if details else {}
        if isinstance(cause, BaseAppError):
            message = message or cause.message
            details.setdefault("cause", cause.to_dict())
        else:
            details.setdefault("cause", f"{type(cause).__name__}: {str(cause)}")
            message = message or str(cause)
        return cls(cause=cause, details=details, message=message)


class InvalidArgumentError(BaseAppError):
    http_status = 400
    code = "INVALID_ARGUMENT"


class InternalServerError(BaseAppError):
    pass


class NotFoundError(BaseAppError):
    http_status = 404
    code = "NOT_FOUND"


class UnauthorizedError(BaseAppError):
    http_status = 401
    code = "UNAUTHORIZED"


class InvalidDataError(BaseAppError):
    http_status = 400
    code = "INVALID_DATA"


class BadRequestError(BaseAppError):
    http_status = 400
    code = "BAD_REQUEST_ERROR"


class AlreadyExistsError(BaseAppError):
    http_status = 409
    code = "AlreadyExists"


class PermissionDeniedError(BaseAppError):
    http_status = 403
    code = "PermissionDenied"


class InvalidOperationError(BaseAppError):
    http_status = 403
    code = "INVALID_OPERATION_ERROR"


class ReorderCollisionError(BaseAppError):
    http_status = 500
    code = "REORDER_COLLISION_ERROR"


class DataExpiredError(BaseAppError):
    http_status = 500
    code = "DATA_EXPIRED_ERROR"


T = TypeVar("T")


def unwrap_or_raise(expr: Optional[T], error: Exception) -> T:
    if expr is None:
        raise error
    return expr
