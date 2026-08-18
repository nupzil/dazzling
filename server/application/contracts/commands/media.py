from typing import List, Optional

from pydantic import BaseModel, Field


class UpdateMediaBasicInfoCommand(BaseModel):
    media_id: int = Field(..., description="媒体 ID")
    description: Optional[str] = Field(None, description="媒体描述")


class FavoriteMediaCommand(BaseModel):
    media_ids: List[int] = Field(..., description="需要添加到收藏的媒体 ID 列表")


class UnfavoriteMediaCommand(BaseModel):
    media_ids: List[int] = Field(..., description="需要取消收藏的媒体 ID 列表")


class ArchiveMediaCommand(BaseModel):
    media_ids: List[int] = Field(..., description="需要移动到回收站的媒体 ID 列表")


class RestoreMediaCommand(BaseModel):
    media_ids: List[int] = Field(..., description="需要从回收站还原的媒体 ID 列表")


class RestoreAllMediaInTrashCommand(BaseModel):
    pass


class MarkDeletedCommand(BaseModel):
    media_ids: List[int] = Field(..., description="需要清除的媒体 ID 列表")


class EmptyTrashCommand(BaseModel):
    pass


class SetMediaTagsCommand(BaseModel):
    media_id: int = Field(..., description="媒体 ID")
    tag_ids: List[int] = Field(..., description="需要设置的标签 ID")


class SetMediaGroupsCommand(BaseModel):
    media_id: int = Field(..., description="媒体 ID")
    group_ids: List[int] = Field(..., description="需要设置的分组 ID")


class AttachTagsToMediaCommand(BaseModel):
    tag_ids: List[int] = Field(..., description="标签 ID 列表")
    media_ids: List[int] = Field(..., description="媒体 ID 列表")


class DetachTagsFromMediaCommand(BaseModel):
    tag_ids: List[int] = Field(..., description="标签ID")
    media_ids: List[int] = Field(..., description="需要移除标签的媒体 ID 列表")


class AddMediaToGroupsCommand(BaseModel):
    group_ids: List[int] = Field(..., description="分组 ID 列表")
    media_ids: List[int] = Field(..., description="媒体 ID 列表")


class RemoveMediaFromGroupsCommand(BaseModel):
    group_ids: List[int] = Field(..., description="分组 ID")
    media_ids: List[int] = Field(..., description="需要删除的媒体 ID 列表")


class MoveMediaBetweenGroupsCommand(BaseModel):
    from_group_id: int = Field(..., description="源分组ID")
    to_group_ids: List[int] = Field(..., description="目标分组ID列表")
    media_ids: List[int] = Field(..., description="媒体 ID 列表")


class MoveMediaBetweenTagsCommand(BaseModel):
    from_tag_id: int = Field(..., description="源标签ID")
    to_tag_ids: List[int] = Field(..., description="目标标签ID列表")
    media_ids: List[int] = Field(..., description="媒体 ID 列表")
