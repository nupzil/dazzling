import datetime
from enum import Enum
from typing import Optional, Any, Literal

from pydantic import BaseModel, Field, conint

import shared.enums
from infrastructure.persistence.models import Media, MediaGroupAssociation


class MediaFilter(BaseModel):
    keyword: Optional[str] = Field(None, description="关键词搜索（支持媒体描述、标签名、文件名等）")
    tag_ids: list[int] = Field(default_factory=list, description="标签过滤：匹配任一标签。当 Scene=TAG 时，只取第一个")
    group_ids: list[int] = Field(default_factory=list, description="分组过滤：匹配任一分组。当 Scene=GROUP 时，只取第一个")
    media_types: list[shared.enums.MediaType] = Field(default_factory=list, description="媒体类型, 为空则代表全部类型")
    created_after: Optional[datetime.datetime] = Field(None, description="时间范围过滤: 起始时间")
    created_before: Optional[datetime.datetime] = Field(None, description="时间范围过滤: 结束时间")
    occurred_after: Optional[datetime.datetime] = Field(None, description="时间范围过滤: 业务发生时间-开始时间")
    occurred_before: Optional[datetime.datetime] = Field(None, description="时间范围过滤: 业务发生时间-结束时间")


class MediaListScene(str, Enum):
    UNSPECIFIED = "UNSPECIFIED"
    TAG = "tag"
    GROUP = "group"
    TRASH = "trash"
    FAVORITE = "favorite"


class MediaListSortField(str, Enum):
    UNSPECIFIED = "UNSPECIFIED"
    CREATED_AT = "created_at"
    OCCURRED_AT = "occurred_at"
    RANKING = "ranking"
    FILE_SIZE = "file_size"

    def to_sql_column(self, scene: MediaListScene) -> Any:
        match self:
            case MediaListSortField.CREATED_AT:
                return Media.created_at
            case MediaListSortField.FILE_SIZE:
                return Media.file_size
            case MediaListSortField.RANKING:
                # 目前只有分组支持
                if scene != MediaListScene.GROUP:
                    raise ValueError("ranking sort only supported in GROUP scene")
                return MediaGroupAssociation.position
            case MediaListSortField.OCCURRED_AT:
                # 业务逻辑映射：发生时间
                match scene:
                    case MediaListScene.FAVORITE:
                        return Media.favorite_at
                    case MediaListScene.TRASH:
                        return Media.trashed_at
                    case MediaListScene.GROUP:
                        return MediaGroupAssociation.created_at
                    case _:
                        return Media.created_at
            case _:
                return Media.created_at


class ListMediaRequest(BaseModel):
    filter: MediaFilter = Field(..., description="通用的过滤条件")
    scene: MediaListScene = Field(default=MediaListScene.UNSPECIFIED, description="数据应用的场景: 收藏列表, 回收站等")
    is_desc: Optional[bool] = Field(default=None, description="是否降序返回 (默认根据排序字段自行选择)")
    sort_by: MediaListSortField = Field(default=MediaListSortField.UNSPECIFIED, description="排序字段, 与 Scene 有关联")
    page_size: int = Field(default=20, ge=1, le=100, description="分页大小")
    page_token: Optional[str] = Field(default=None, description="分页 token, 第一页传递 None")

    def get_effective_sort(self) -> tuple[Any, bool]:
        """
        获取最终的排序字段和方向。
        逻辑优先级：用户显式指定的 sort_by > Scene 默认 sort_by
        排序方向：如果用户没传 is_desc，则根据字段特性选择最符合直觉的默认值
        """
        effective_sort = self.sort_by
        if self.sort_by == MediaListSortField.UNSPECIFIED:
            match self.scene:
                case MediaListScene.GROUP:
                    effective_sort = MediaListSortField.RANKING
                case MediaListScene.FAVORITE | MediaListScene.TRASH:
                    effective_sort = MediaListSortField.OCCURRED_AT
                case _:
                    effective_sort = MediaListSortField.CREATED_AT

        field_default_desc = True
        if effective_sort in (MediaListSortField.RANKING, MediaListSortField.FILE_SIZE):
            field_default_desc = False

        if self.is_desc is not None:
            effective_desc = self.is_desc
        else:
            effective_desc = field_default_desc

        column = effective_sort.to_sql_column(self.scene)
        return column, effective_desc


class TimelineRequest(BaseModel):
    filter: MediaFilter = Field(..., description="通用的过滤条件")
    scene: MediaListScene = Field(default=MediaListScene.UNSPECIFIED, description="数据应用的场景: 收藏列表, 回收站等")
    precision: Literal["DAY", "MONTH"] = Field(default="DAY", description="聚合粒度")

    def get_group_by_column(self) -> Any:
        """Timeline 聚合所依赖的列"""
        # Timeline 永远是时间线，所以不涉及 RANKING 和 FILE_SIZE
        # 逻辑与 OCCURRED_AT 保持一致即可
        return MediaListSortField.OCCURRED_AT.to_sql_column(self.scene)


class ColdDiscoveryQuery(BaseModel):
    limit: conint(ge=1, le=50) = Field(default=10, description="随机返回的媒体数量，范围为 1 到 50")


class GlobalRandomMediaQuery(BaseModel):
    limit: conint(ge=1, le=50) = Field(default=10, description="随机返回的媒体数量，范围为 1 到 50")
    media_types: list[shared.enums.MediaType] = Field(default_factory=list, description="媒体类型")


class HotTopMediaQuery(BaseModel):
    limit: conint(ge=1, le=50) = Field(default=10, description="随机返回的媒体数量，范围为 1 到 50")
    media_types: list[shared.enums.MediaType] = Field(default_factory=list, description="媒体类型")
