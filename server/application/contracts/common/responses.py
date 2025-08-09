from pydantic import BaseModel, Field
from typing import TypeVar, Generic, List

from application.contracts.common import Pager

T = TypeVar("T")


class PaginatedResult(BaseModel, Generic[T]):
    page: int = Field(..., description="当前页码")
    page_size: int = Field(..., description="每页数量")
    total_items: int = Field(..., description="总记录数")
    items: List[T] = Field(..., description="列表数据")

    @classmethod
    def from_list(cls, items: List[T], total: int, pager: Pager):
        return cls(items=items, page=pager.page, page_size=pager.page_size, total_items=total)


class ListResult(BaseModel, Generic[T]):
    total: int = Field(..., description="总记录数")
    items: List[T] = Field(..., description="列表数据")

    @classmethod
    def from_list(cls, items: List[T]):
        return cls(items=items, total=len(items))
