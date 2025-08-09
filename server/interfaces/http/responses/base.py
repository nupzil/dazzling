from pydantic import BaseModel, Field
from typing import Dict, Any, TypeVar, Generic, List

T = TypeVar("T")


def to_camel(string: str) -> str:
    parts = string.split("_")
    return parts[0] + "".join(word.capitalize() for word in parts[1:])


class BaseResponse(BaseModel):
    model_config = {
        "alias_generator": to_camel,
        "populate_by_name": True,
        "coerce_numbers_to_str": True,
        "use_enum_values": True,
    }


class PaginatedResponse(BaseResponse, Generic[T]):
    page: int = Field(..., description="当前页码")
    page_size: int = Field(..., description="每页数量")
    total_items: int = Field(..., description="总记录数")
    items: List[T] = Field(..., description="列表数据")


class ListResponse(BaseResponse, Generic[T]):
    total: int = Field(..., description="总记录数")
    items: List[T] = Field(..., description="列表数据")


class ErrorResponse(BaseResponse):
    code: str = Field(..., description="错误代码")
    message: str = Field(..., description="错误消息")
    details: Dict[str, Any] = Field(default={}, description="错误详情-生产环境不返回")

    model_config = {"json_encoders": {set: list}}
