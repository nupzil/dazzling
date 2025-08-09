from typing import Optional
from pydantic import BaseModel, Field


class Pager(BaseModel):
    page: int = Field(1, ge=1, description="页码，从1开始")
    page_size: int = Field(10, ge=1, le=100, description="每页数量，最大100")

    def get_offset(self) -> int:
        return (self.page - 1) * self.page_size

    def get_limit(self) -> int:
        return self.page_size


class CursorPager(BaseModel):
    # 基于游标的分页请求参数
    limit: int = Field(10, ge=1, le=100, description="限制数量")
    cursor: Optional[str] = Field(None, description="分页游标")
