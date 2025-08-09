import abc
from typing import Any

from pydantic import BaseModel, Field, ConfigDict

from application.contracts.common import Pager


def to_camel(string: str) -> str:
    parts = string.split("_")
    return parts[0] + "".join(word.capitalize() for word in parts[1:])


class BaseRequest(BaseModel):
    model_config = {
        "extra": "ignore",
        "alias_generator": to_camel,
        "populate_by_name": True,
        "coerce_numbers_to_str": True,
        "str_strip_whitespace": True,
        "use_enum_values": True,
    }

    @abc.abstractmethod
    def into(self, *args) -> Any: ...


class Pagination(BaseRequest):
    page: int = Field(1, ge=1, description="页码，从1开始")
    page_size: int = Field(10, ge=1, le=100, description="每页数量，最大100")

    def into(self) -> Pager:
        return Pager(page=self.page, page_size=self.page_size)


class CreatedResult(BaseRequest):
    def into(self, *args) -> Any:
        raise NotImplemented

    id: str = Field(..., description="ID")
