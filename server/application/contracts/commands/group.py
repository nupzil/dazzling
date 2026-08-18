from typing import List, Optional
from pydantic import BaseModel, Field


class CreateGroupCommand(BaseModel):
    name: str = Field(..., description="分组名称")
    description: Optional[str] = Field(None, description="分组描述")


class UpdateGroupProfileCommand(BaseModel):
    group_id: int = Field(..., description="分组ID")
    name: Optional[str] = Field(default=None, description="分组名称")
    description: Optional[str] = Field(default=None, description="分组描述")


class DeleteGroupsCommand(BaseModel):
    group_ids: List[int] = Field(..., description="分组id")


class SetGroupCoverMediaCommand(BaseModel):
    group_id: int = Field(..., description="分组ID")
    cover_id: Optional[int] = Field(default=None, description="封面媒体，必须是分组内的媒体")


class MergeGroupsCommand(BaseModel):
    target_id: int = Field(..., description="目标分组 ID，合并后的标签")
    source_ids: List[int] = Field(..., description="要合并的源 ID 列表")


class AddMembersToGroupCommand(BaseModel):
    group_id: int = Field(..., description="分组ID")
    media_ids: List[int] = Field(..., description="选中的媒体ID列表")


class RemoveMembersFromGroupCommand(BaseModel):
    group_id: int = Field(..., description="分组ID")
    media_ids: List[int] = Field(..., description="选中的媒体ID列表")


class ClearGroupMembersCommand(BaseModel):
    group_ids: List[int] = Field(..., description="分组ID")


class MoveGroupMemberCommand(BaseModel):
    group_id: int = Field(..., description="分组 ID")
    media_id: int = Field(..., description="移动的媒体 ID")
    prev_id: Optional[int] = Field(..., description="前一个媒体的 ID, 如果没有传递None")
    next_id: Optional[int] = Field(..., description="后一个媒体的 ID, 如果没有传递None")


# 全量排序方法
class ReorderGroupsCommand(BaseModel):
    # 必须是完整的
    ordered_ids: List[int] = Field(..., description="按顺序排列的完整分组ID列表")


# 全量排序方法
class SortGroupMembersCommand(BaseModel):
    group_id: int = Field(..., description="分组ID")
    # 必须是完整的
    ordered_ids: List[int] = Field(..., description="按顺序排列的完整分组ID列表")
