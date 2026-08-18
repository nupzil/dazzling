from pydantic import Field
from datetime import datetime
from typing import Optional, List, Any

from shared.enums import MediaType, ResolutionLevel
from interfaces.http.requests.base import BaseRequest, Pagination
from application.contracts.commands import (
    SetMediaTagsCommand,
    SetMediaGroupsCommand,
    AttachTagsToMediaCommand,
    UpdateMediaBasicInfoCommand,
    AddMediaToGroupsCommand,
    MoveMediaBetweenGroupsCommand,
    MoveMediaBetweenTagsCommand, DetachTagsFromMediaCommand, FavoriteMediaCommand, UnfavoriteMediaCommand,
    ArchiveMediaCommand, RestoreMediaCommand, MarkDeletedCommand, RemoveMediaFromGroupsCommand,
)
from application.contracts.queries import (
    MediaQuery,
    ImageMediaQuery,
    VideoMediaQuery,
    MediaSortOption,
    ImageMediaSortOption,
    VideoMediaSortOption,
)


class BaseMediaRequest(BaseRequest):
    def into(self) -> Any:
        raise NotImplemented

    pager: Pagination = Field(default_factory=Pagination, description="分页参数")
    tags: List[str] = Field(default_factory=list, description="标签过滤（Tag ID 列表）")
    groups: List[str] = Field(default_factory=list, description="分组过滤（Group ID 列表）")
    created_after: Optional[datetime] = Field(
        default=None, description="起始创建时间（含），格式为 ISO 8601 格式字符串。"
    )
    created_before: Optional[datetime] = Field(
        default=None, description="起始创建时间（含），格式为 ISO 8601 格式字符串。"
    )


class MediaRequest(BaseMediaRequest):
    sort: MediaSortOption = Field(default_factory=MediaSortOption, description="排序选项（可选）")
    type: List[MediaType] = Field(default_factory=list, description="媒体类型过滤（为空时表示全部）")

    def into(self) -> MediaQuery:
        return MediaQuery(
            sort=self.sort,
            type=self.type,
            tags=self.tags,
            groups=self.groups,
            pager=self.pager.into(),
            created_after=self.created_after,
            created_before=self.created_before,
        )


class ImageMediaRequest(BaseMediaRequest):
    sort: ImageMediaSortOption = Field(default_factory=ImageMediaSortOption, description="排序选项")
    resolution: List[ResolutionLevel] = Field(default_factory=list, description="分辨率 See ResolutionLevel")

    def into(self) -> ImageMediaQuery:
        return ImageMediaQuery(
            sort=self.sort,
            tags=self.tags,
            groups=self.groups,
            pager=self.pager.into(),
            resolution=self.resolution,
            created_after=self.created_after,
            created_before=self.created_before,
        )


class VideoMediaRequest(BaseMediaRequest):
    sort: VideoMediaSortOption = Field(default_factory=VideoMediaSortOption, description="排序选项")
    resolution: List[ResolutionLevel] = Field(default_factory=list, description="分辨率 See ResolutionLevel")

    def into(self) -> VideoMediaQuery:
        return VideoMediaQuery(
            sort=self.sort,
            tags=self.tags,
            groups=self.groups,
            pager=self.pager.into(),
            resolution=self.resolution,
            created_after=self.created_after,
            created_before=self.created_before,
        )


class UpdateMediaBasicInfoRequest(BaseRequest):
    description: Optional[str] = Field(default=None, description="媒体描述")

    def into(self, media_id: int) -> UpdateMediaBasicInfoCommand:
        return UpdateMediaBasicInfoCommand(media_id=media_id, description=self.description)


class FavoriteMediaRequest(BaseRequest):
    media_ids: List[str] = Field(..., description="媒体 ID 列表")

    def into(self) -> FavoriteMediaCommand:
        return FavoriteMediaCommand(media_ids=self.media_ids)


class UnfavoriteMediaRequest(BaseRequest):
    media_ids: List[str] = Field(..., description="媒体 ID 列表")

    def into(self) -> UnfavoriteMediaCommand:
        return UnfavoriteMediaCommand(media_ids=self.media_ids)


class ArchiveMediaRequest(BaseRequest):
    media_ids: List[str] = Field(..., description="需要移动到回收站的媒体 ID 列表")

    def into(self) -> ArchiveMediaCommand:
        return ArchiveMediaCommand(media_ids=self.media_ids)


class RestoreMediaRequest(BaseRequest):
    media_ids: List[str] = Field(..., description="需要从回收站还原的媒体 ID 列表")

    def into(self) -> RestoreMediaCommand:
        return RestoreMediaCommand(media_ids=self.media_ids)


class MarkDeletedRequest(BaseRequest):
    media_ids: List[str] = Field(..., description="需要清除的媒体 ID 列表")

    def into(self) -> MarkDeletedCommand:
        return MarkDeletedCommand(media_ids=self.media_ids)


class SetMediaTagsRequest(BaseRequest):
    tag_ids: List[str] = Field(..., description="需要设置的标签 ID")

    def into(self, media_id: int) -> SetMediaTagsCommand:
        return SetMediaTagsCommand(media_id=media_id, tag_ids=self.tag_ids)


class SetMediaGroupsRequest(BaseRequest):
    group_ids: List[str] = Field(..., description="需要设置的标签 ID")

    def into(self, media_id: int) -> SetMediaGroupsCommand:
        return SetMediaGroupsCommand(media_id=media_id, group_ids=self.group_ids)


class AttachTagsToMediaRequest(BaseRequest):
    tag_ids: List[str] = Field(..., description="标签 ID 列表")
    media_ids: List[str] = Field(..., description="媒体 ID 列表")

    def into(self) -> AttachTagsToMediaCommand:
        return AttachTagsToMediaCommand(media_ids=self.media_ids, tag_ids=self.tag_ids)


class DetachTagsFromMediaRequest(BaseRequest):
    media_ids: List[str] = Field(..., description="需要移除标签的媒体 ID 列表")

    def into(self, tag_id: int) -> DetachTagsFromMediaCommand:
        return DetachTagsFromMediaCommand(tag_ids=[tag_id], media_ids=self.media_ids)


class AddMediaToGroupsRequest(BaseRequest):
    group_ids: List[str] = Field(..., description="分组 ID 列表")
    media_ids: List[str] = Field(..., description="媒体 ID 列表")

    def into(self) -> AddMediaToGroupsCommand:
        return AddMediaToGroupsCommand(media_ids=self.media_ids, group_ids=self.group_ids)


class RemoveMediaFromGroupsRequest(BaseRequest):
    media_ids: List[str] = Field(..., description="需要添加到分组的媒体 ID 列表")

    def into(self, group_id: int) -> RemoveMediaFromGroupsCommand:
        return RemoveMediaFromGroupsCommand(group_ids=[group_id], media_ids=self.media_ids)


class MoveMediaBetweenGroupsRequest(BaseRequest):
    from_group: str = Field(..., description="源分组ID")
    to_groups: List[str] = Field(..., description="目标分组ID列表")
    media_ids: List[str] = Field(..., description="媒体 ID 列表")

    def into(self) -> MoveMediaBetweenGroupsCommand:
        return MoveMediaBetweenGroupsCommand(
            media_ids=self.media_ids, from_group=self.from_group, to_groups=self.to_groups
        )


class MoveMediaBetweenTagsRequest(BaseRequest):
    from_tag: str = Field(..., description="源标签ID")
    to_tags: List[str] = Field(..., description="目标标签ID列表")
    media_ids: List[str] = Field(..., description="媒体 ID 列表")

    def into(self) -> MoveMediaBetweenTagsCommand:
        return MoveMediaBetweenTagsCommand(media_ids=self.media_ids, from_tag=self.from_tag, to_tags=self.to_tags)
