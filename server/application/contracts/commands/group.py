from typing import List, Optional
from pydantic import BaseModel, Field


class CreateGroupCommand(BaseModel):
    name: str = Field(..., description="分组名称")
    cover_id: Optional[int] = Field(None, description="封面媒体 ID")
    description: Optional[str] = Field(None, description="分组描述")


class UpdateGroupCommand(BaseModel):
    group_id: int = Field(..., description="分组ID")
    cover_id: Optional[int] = Field(default=None, description="封面媒体 ID")
    name: Optional[str] = Field(default=None, description="分组名称")
    description: Optional[str] = Field(default=None, description="分组描述")


class DeleteGroupCommand(BaseModel):
    group_id: int = Field(..., description="分组id")


class ReorderGroupMediaCommand(BaseModel):
    group_id: int = Field(..., description="分组ID")
    ordered_media_ids: List[int] = Field(
        ..., description="按新顺序排列的媒体 ID 列表（可以是子集，仅包含顺序发生变化的部分）"
    )


class ReorderGroupCommand(BaseModel):
    ordered_ids: List[int] = Field(..., description="按顺序排列的分组ID列表")


class AddMediaToGroupCommand(BaseModel):
    group_id: int = Field(..., description="分组 ID")
    media_ids: List[int] = Field(..., description="需要添加到分组的媒体 ID 列表")


class RemoveMediaFromGroupCommand(BaseModel):
    group_id: int = Field(..., description="分组 ID")
    media_ids: List[int] = Field(..., description="需要删除的媒体 ID 列表")


class EmptyGroupCommand(BaseModel):
    group_id: int = Field(..., description="分组ID")
