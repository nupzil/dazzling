from datetime import datetime
from typing import Literal, Annotated, Union, List, Optional

from pydantic import Field, BaseModel

from shared.enums import ResolutionLevel, MediaType
from shared.object_values import EntityRef


class ImageResult(BaseModel):
    id: int = Field(..., description="全局唯一ID（int64）")
    sha1: str = Field(..., description="文件 Hash 值")
    width: int = Field(..., description="宽度")
    height: int = Field(..., description="高度")
    extension: str = Field(..., description="文件扩展名（不带点）")
    blur_hash: str = Field(..., description="blurHash（可以用作加载中状态）")
    file_size: int = Field(..., description="文件大小")
    file_name: str = Field(..., description="文件名称（可能是无意义的，但是可能会存在作为备注的信息）")
    mime_type: str = Field(..., description="mimetype")
    url: str = Field(..., description="临时在线地址")
    sharpness_score: float = Field(..., description="清晰度质量评分（越大越好）")
    resolution: ResolutionLevel = Field(..., description="分辨率（HD、4k）")
    created_at: datetime = Field(..., description="入库时间")


class VideoResult(BaseModel):
    id: int = Field(..., description="全局唯一ID（int64）")
    sha1: str = Field(..., description="文件 Hash 值")
    width: int = Field(..., description="宽度")
    height: int = Field(..., description="高度")
    duration: float = Field(..., description="持续时间")
    extension: str = Field(..., description="文件扩展名（不带点）")
    blur_hash: str = Field(..., description="视频封面的 blurHash")
    file_size: int = Field(..., description="文件大小")
    file_name: str = Field(..., description="文件名称（可能是无意义的，但是可能会存在作为备注的信息）")
    mime_type: str = Field(..., description="mimetype")
    created_at: datetime = Field(..., description="入库时间")
    url: str = Field(..., description="临时在线地址")
    cover_image: str = Field(..., description="视频封面的 OSS 临时在线地址")
    bitrate: int = Field(..., description="比特率（kbps）")
    frame_rate: float = Field(..., description="帧率")
    frame_count: int = Field(..., description="总帧数")
    codec: str = Field(..., description="视频编码格式（如 H.264）")
    format: str = Field(..., description="视频封装格式（如 mp4、avi）")
    resolution: ResolutionLevel = Field(..., description="分辨率（HD、4k）")
    sharpness_score: float = Field(..., description="清晰度质量评分（从内容关键帧计算得出，越大越好）")


class ImageMediaResult(BaseModel):
    id: int = Field(..., description="全局唯一ID（int64）")
    type: Literal["image"] = Field(..., description="媒体类型（枚举值）")
    created_at: datetime = Field(..., description="入库时间")
    updated_at: datetime = Field(..., description="修改时间")
    trashed_at: Optional[datetime] = Field(default=None, description="移入回收站的时间")
    deleted_at: Optional[datetime] = Field(default=None, description="是否已经准备删除了")
    favorite_at: Optional[datetime] = Field(default=None, description="添加到收藏的时间")
    is_trashed: bool = Field(..., description="是否位于回收站")
    is_favorite: bool = Field(..., description="是否已被收藏")
    description: str = Field(default="", description="媒体描述（默认为空字符）")
    image: ImageResult = Field(..., description="See ImageResult for details")

    tags: List[EntityRef] = Field(..., description="关联的标签信息")
    groups: List[EntityRef] = Field(..., description="关联的相册信息")


class VideoMediaResult(BaseModel):
    id: int = Field(..., description="全局唯一ID（int64）")
    type: Literal["video"] = Field(..., description="媒体类型（枚举值）")
    created_at: datetime = Field(..., description="入库时间")
    updated_at: datetime = Field(..., description="修改时间")
    description: str = Field("", description="媒体描述（默认为空字符）")
    video: VideoResult = Field(..., description="See VideoResult for details")

    trashed_at: Optional[datetime] = Field(default=None, description="移入回收站的时间")
    deleted_at: Optional[datetime] = Field(default=None, description="是否已经准备删除了")
    favorite_at: Optional[datetime] = Field(default=None, description="添加到收藏的时间")

    is_trashed: bool = Field(..., description="是否位于回收站")
    is_favorite: bool = Field(..., description="是否已被收藏")

    tags: List[EntityRef] = Field(..., description="关联的标签信息")
    groups: List[EntityRef] = Field(..., description="关联的相册信息")


MediaResult = Annotated[Union[ImageMediaResult, VideoMediaResult], Field(discriminator="type")]


class MediaCluster(BaseModel):
    id: int = Field(..., description="自增ID")
    type: MediaType = Field(..., description="媒体类型")
    algo: str = Field(..., description="算法：phash、vgg、resnet等")
    created_at: datetime = Field(..., description="入库时间")
    items: List[MediaResult] = Field(..., description="媒体列表")
    count: int = Field(..., description="集合总数")


class CursorMediaListResult(BaseModel):
    total: int
    items: List[MediaResult]
    next_cursor: Optional[str]


class TimelineResult(BaseModel):
    count: int = Field(..., description="该时段内的媒体总数")
    date_str: str = Field(..., description="后端根据当前 Scene 和聚合粒度生成的默认显示字符串")
    start_timestamp: int = Field(..., description="该时段的起始时间戳（秒/毫秒），用于前端进行自定义格式化或逻辑判断")
    end_timestamp: int = Field(..., description="该时段的结束时间戳。")

