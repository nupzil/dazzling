from pydantic import Field
from datetime import datetime
from typing import List, Optional

from shared.enums import MediaType
from application.contracts.queries import GroupMediaQuery
from interfaces.http.requests.base import BaseRequest, Pagination
from application.contracts.commands import (
    UpdateGroupProfileCommand,
    CreateGroupCommand,
    ReorderGroupsCommand,
)


class GroupMediaReqeust(BaseRequest):
    pager: Pagination = Field(default_factory=Pagination, description="分页参数（可选），包括页码与每页大小")
    tags: List[int] = Field(
        default_factory=list, description="标签 ID 列表（可选）。若提供多个标签，表示媒体需同时包含所有标签（AND 关系）"
    )
    type: List[MediaType] = Field(
        default_factory=list,
        description="媒体类型过滤（可选）。为空时表示不过滤类型；若提供多个类型，满足任一即匹配（OR 关系）",
    )
    created_after: Optional[datetime] = Field(
        default=None, description="创建时间下限（可选，含边界）。格式为 ISO 8601 格式字符串，表示媒体创建时间需 ≥ 此值"
    )
    created_before: Optional[datetime] = Field(
        default=None, description="创建时间上限（可选，含边界）。格式为 ISO 8601 格式字符串，表示媒体创建时间需 ≤ 此值"
    )

    def into(self, group_id: int) -> GroupMediaQuery:
        return GroupMediaQuery(
            tags=self.tags,
            type=self.type,
            group_id=group_id,
            pager=self.pager.into(),
            created_after=self.created_after,
            created_before=self.created_before,
        )


class UpdateGroupProfileRequest(BaseRequest):
    name: Optional[str] = Field(default=None, description="分组名称")
    description: Optional[str] = Field(default=None, description="分组描述")

    def into(self, group_id: int) -> UpdateGroupProfileCommand:
        return UpdateGroupProfileCommand(group_id=group_id, name=self.name, description=self.description)


class CreateGroupRequest(BaseRequest):
    name: str = Field(..., description="分组名称")
    description: Optional[str] = Field(default=None, description="分组描述")

    def into(self) -> CreateGroupCommand:
        return CreateGroupCommand(
            name=self.name,
            description=self.description,
        )


class ReorderGroupsRequest(BaseRequest):
    ordered_ids: List[str] = Field(..., description="按顺序排列的分组ID列表")

    def into(self) -> ReorderGroupsCommand:
        return ReorderGroupsCommand(ordered_ids=self.ordered_ids)
