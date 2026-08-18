from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field

from application.contracts.common import Pager
from shared.enums import MediaType


class ListGroupQuery(BaseModel):
    order_desc: bool = Field(default=False, description="是否倒序排序（顺序由 position 字段控制）")


class GroupMediaQuery(BaseModel):
    # 后端核心媒体查询模型，用于按条件过滤某一分组（group_id）下的媒体资源。
    # 注意：前端参数格式应由上层转换适配为本结构。

    group_id: int = Field(..., description="目标分组 ID（必填）")
    pager: Pager = Field(default_factory=Pager, description="分页参数（可选），包括页码与每页大小")
    tags: List[int] = Field(
        default_factory=list, description="标签 ID 列表（可选）。若提供多个标签，表示媒体需同时包含所有标签（AND 关系）"
    )
    type: List[MediaType] = Field(
        default_factory=list,
        description="媒体类型过滤（可选）。为空时表示不过滤类型；若提供多个类型，满足任一即匹配（OR 关系）",
    )
    created_after: Optional[datetime] = Field(
        default=None, description="创建时间下限（可选，含边界）。格式为 Unix 毫秒时间戳，表示媒体创建时间需 ≥ 此值"
    )
    created_before: Optional[datetime] = Field(
        default=None, description="创建时间上限（可选，含边界）。格式为 Unix 毫秒时间戳，表示媒体创建时间需 ≤ 此值"
    )


class GroupImageMediaQuery(GroupMediaQuery):
    type: Optional[List[MediaType]] = Field(default=None, exclude=True)


class GroupVideoMediaQuery(GroupMediaQuery):
    type: Optional[List[MediaType]] = Field(default=None, exclude=True)
