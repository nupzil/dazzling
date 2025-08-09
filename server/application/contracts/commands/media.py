from typing import List

from pydantic import BaseModel, Field


class SetTagsToMediaCommand(BaseModel):
    media_id: int = Field(..., description="媒体 ID")
    tag_ids: List[int] = Field(..., description="需要设置的标签 ID")


class SetGroupsToMediaCommand(BaseModel):
    media_id: int = Field(..., description="媒体 ID")
    group_ids: List[int] = Field(..., description="需要设置的分组 ID")


class AddTagsToMediaCommand(BaseModel):
    media_id: int = Field(..., description="媒体 ID")
    tag_ids: List[int] = Field(..., description="需要添加的标签 ID")


class RemoveTagsFromMediaCommand(BaseModel):
    media_id: int = Field(..., description="媒体 ID")
    tag_ids: List[int] = Field(..., description="需要删除的标签 ID")


class DeleteMediaCommand(BaseModel):
    media_ids: List[int] = Field(..., description="需要删除的媒体 ID 列表")


class MoveToTrashCommand(BaseModel):
    media_ids: List[int] = Field(..., description="需要移动到回收站的媒体 ID 列表")


class RestoreTrashItemsCommand(BaseModel):
    media_ids: List[int] = Field(..., description="需要从回收站还原的媒体 ID 列表")


class RestoreAllTrashCommand(BaseModel):
    pass


class DeleteTrashItemsCommand(BaseModel):
    media_ids: List[int] = Field(..., description="需要清除的媒体 ID 列表")


class DeleteAllTrashCommand(BaseModel):
    pass


class AddMediaToFavoriteCommand(BaseModel):
    media_ids: List[int] = Field(..., description="需要添加到收藏的媒体 ID 列表")


class RemoveMediaFromFavoriteCommand(BaseModel):
    media_ids: List[int] = Field(..., description="需要取消收藏的媒体 ID 列表")


class AddTagsToMediasCommand(BaseModel):
    media_ids: List[int] = Field(..., description="媒体 ID 列表")
    tag_ids: List[int] = Field(..., description="标签 ID 列表")


class AddGroupsToMediasCommand(BaseModel):
    group_ids: List[int] = Field(..., description="分组 ID 列表")
    media_ids: List[int] = Field(..., description="媒体 ID 列表")


class MoveMediaBetweenGroupsCommand(BaseModel):
    from_group: int = Field(..., description="源分组ID")
    to_groups: List[int] = Field(..., description="目标分组ID列表")
    media_ids: List[int] = Field(..., description="媒体 ID 列表")


class MoveMediaBetweenTagsCommand(BaseModel):
    from_tag: int = Field(..., description="源标签ID")
    to_tags: List[int] = Field(..., description="目标标签ID列表")
    media_ids: List[int] = Field(..., description="媒体 ID 列表")
