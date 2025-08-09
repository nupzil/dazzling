from pydantic import Field
from datetime import datetime
from typing import List, Optional

from shared.enums import MediaType
from application.contracts.queries import GroupMediaQuery
from interfaces.http.requests.base import BaseRequest, Pagination
from application.contracts.commands import (
    UpdateGroupCommand,
    CreateGroupCommand,
    AddMediaToGroupCommand,
    RemoveMediaFromGroupCommand,
    ReorderGroupCommand,
    ReorderGroupMediaCommand,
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


class UpdateGroupRequest(BaseRequest):
    name: Optional[str] = Field(default=None, description="分组名称")
    description: Optional[str] = Field(default=None, description="分组描述")

    def into(self, group_id: int) -> UpdateGroupCommand:
        return UpdateGroupCommand(group_id=group_id, name=self.name, description=self.description)


class CreateGroupRequest(BaseRequest):
    name: str = Field(..., description="分组名称")
    description: Optional[str] = Field(default=None, description="分组描述")
    cover_id: Optional[str] = Field(default=None, description="封面媒体 ID")

    def into(self) -> CreateGroupCommand:
        return CreateGroupCommand(
            name=self.name,
            cover_id=int(self.cover_id) if self.cover_id is not None else None,
            description=self.description,
        )


class AddMediaToGroupRequest(BaseRequest):
    media_ids: List[str] = Field(..., description="需要添加到分组的媒体 ID 列表")

    def into(self, group_id: int) -> AddMediaToGroupCommand:
        return AddMediaToGroupCommand(group_id=group_id, media_ids=self.media_ids)


class RemoveMediaFromGroupRequest(BaseRequest):
    media_ids: List[str] = Field(..., description="需要添加到分组的媒体 ID 列表")

    def into(self, group_id: int) -> RemoveMediaFromGroupCommand:
        return RemoveMediaFromGroupCommand(group_id=group_id, media_ids=self.media_ids)


class ReorderGroupMediaRequest(BaseRequest):
    ordered_media_ids: List[str] = Field(
        ..., description="按新顺序排列的媒体 ID 列表（可以是子集，仅包含顺序发生变化的部分）"
    )

    def into(self, group_id: int) -> ReorderGroupMediaCommand:
        return ReorderGroupMediaCommand(ordered_media_ids=self.ordered_media_ids)


class ReorderGroupRequest(BaseRequest):
    ordered_ids: List[str] = Field(..., description="按顺序排列的分组ID列表")

    def into(self) -> ReorderGroupCommand:
        return ReorderGroupCommand(ordered_ids=self.ordered_ids)
