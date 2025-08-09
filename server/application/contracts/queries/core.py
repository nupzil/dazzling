from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field

from application.contracts.common import Pager
from shared.enums import SortOrder, MediaType, ResolutionLevel, SortableFieldEnum
from infrastructure.persistence.models import Media, Image, Video


class MediaSortField(SortableFieldEnum):
    created_at = "created_at"

    def get_sort_table_name(self) -> str:
        match self:
            case MediaSortField.created_at:
                return Media.__tablename__
            case _:
                raise ValueError("Unsupported sort field")


class MediaSortOption(BaseModel):
    order: SortOrder = Field(default=SortOrder.desc, description="排序方向")
    field: MediaSortField = Field(default=MediaSortField.created_at, description="排序字段")


class ImageMediaSortField(SortableFieldEnum):
    size = "file_size"
    resolution = "width"
    created_at = "created_at"

    def get_sort_table_name(self) -> str:
        match self:
            case ImageMediaSortField.created_at:
                return Media.__tablename__
            case ImageMediaSortField.size:
                return Image.__tablename__
            case ImageMediaSortField.resolution:
                return Image.__tablename__
            case _:
                raise ValueError("Unsupported sort field")


class ImageMediaSortOption(BaseModel):
    order: SortOrder = Field(default=SortOrder.desc, description="排序方向")
    field: ImageMediaSortField = Field(default=ImageMediaSortField.created_at, description="排序字段")


class VideoMediaSortField(SortableFieldEnum):
    size = "file_size"
    duration = "duration"
    resolution = "width"
    created_at = "created_at"

    def get_sort_table_name(self) -> str:
        match self:
            case VideoMediaSortField.created_at:
                return Media.__tablename__
            case VideoMediaSortField.size:
                return Video.__tablename__
            case VideoMediaSortField.resolution:
                return Video.__tablename__
            case VideoMediaSortField.duration:
                return Video.__tablename__
            case _:
                raise ValueError("Unsupported sort field")


class VideoMediaSortOption(BaseModel):
    order: SortOrder = Field(default=SortOrder.desc, description="排序方向")
    field: VideoMediaSortField = Field(default=VideoMediaSortField.created_at, description="排序字段")


class _BaseMediaQuery(BaseModel):
    pager: Pager = Field(default_factory=Pager, description="分页参数")
    tags: List[int] = Field(default_factory=list, description="标签过滤（Tag ID 列表）")
    groups: List[int] = Field(default_factory=list, description="分组过滤（Group ID 列表）")
    created_after: Optional[datetime] = Field(default=None, description="起始创建时间（含）")
    created_before: Optional[datetime] = Field(default=None, description="起始创建时间（含）")


class MediaQuery(_BaseMediaQuery):
    sort: MediaSortOption = Field(default_factory=MediaSortOption, description="排序选项（可选）")
    type: Optional[List[MediaType]] = Field(default=None, description="媒体类型过滤（为空时表示全部）")


class MediaDetailQuery(BaseModel):
    media_id: int = Field(..., description="媒体ID")


class ImageMediaQuery(_BaseMediaQuery):
    sort: ImageMediaSortOption = Field(default_factory=ImageMediaSortOption, description="排序选项")
    resolution: List[ResolutionLevel] = Field(default_factory=list, description="分辨率 See ResolutionLevel")


class VideoMediaQuery(_BaseMediaQuery):
    sort: VideoMediaSortOption = Field(default_factory=VideoMediaSortOption, description="排序选项")
    resolution: List[ResolutionLevel] = Field(default_factory=list, description="分辨率 See ResolutionLevel")
