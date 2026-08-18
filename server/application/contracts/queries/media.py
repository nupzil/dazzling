from pydantic import BaseModel, Field, conint

import shared.enums
from application.contracts.common import Pager
from shared.enums import SimilarMethod


class RandomImageMediaFileQuery(BaseModel):
    pass


class RandomVideoMediaFileQuery(BaseModel):
    pass


class RandomImageMediaQuery(BaseModel):
    limit: conint(ge=1, le=50) = Field(default=10, description="随机返回的媒体数量，范围为 1 到 50")


class RandomVideoMediaQuery(BaseModel):
    limit: conint(ge=1, le=50) = Field(default=10, description="随机返回的媒体数量，范围为 1 到 50")


class ImageSimilarityQuery(BaseModel):
    media_id: int = Field(..., description="图片媒体 id（Media.id）")
    method: SimilarMethod = Field(default=SimilarMethod.vgg, description="查找算法")
    limit: conint(ge=1, le=101) = Field(default=10, description="随机返回的媒体数量，范围为 1 到 50")


class SimilarityClustersQuery(BaseModel):
    type: shared.enums.MediaType = Field(default=shared.enums.MediaType.IMAGE, description="媒体类型")
    pager: Pager = Field(default_factory=Pager, description="分页参数")
    method: SimilarMethod = Field(default=SimilarMethod.vgg, description="查找算法")


class SimilarityMediaClusterQuery(BaseModel):
    pager: Pager = Field(default_factory=Pager, description="分页参数")
    cluster_id: int = Field(..., description="集合ID")


class VideoSimilarityQuery(BaseModel):
    media_id: int = Field(..., description="视频媒体 id（Media.id）")
    method: SimilarMethod = Field(default=SimilarMethod.vgg, description="查找算法")
    limit: conint(ge=1, le=101) = Field(default=10, description="随机返回的媒体数量，范围为 1 到 50")


class TrashMediaQuery(BaseModel):
    pager: Pager = Field(default_factory=Pager, description="分页参数")


class FavoriteMediaQuery(BaseModel):
    pager: Pager = Field(default_factory=Pager, description="分页参数")


class UntaggedMediaQuery(BaseModel):
    last_id: int = Field(..., description="cursor")
    limit: conint(ge=10, le=50) = Field(default=10, description="随机返回的媒体数量，范围为 10 到 50")


class MediaStatsQuery(BaseModel):
    pass


class MediaLibraryStatisticsQuery(BaseModel):
    pass
