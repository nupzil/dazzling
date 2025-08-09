from datetime import datetime
from pydantic import Field
from typing import Literal, List, Optional, Annotated, Union

from application.contracts.results.media import CursorMediaListResult
from application.contracts.results.wapper import SimilarityVideoResult
from interfaces.http.responses.base import BaseResponse
from shared.object_values import EntityRef
from shared.enums import TaskStatus, ResolutionLevel, MediaType

from application.contracts.results import (
    ImageResult,
    VideoResult,
    ImageMediaResult,
    VideoMediaResult,
    TagResult,
    GroupResult,
    TaskResult,
    SchedulerTaskResult,
    SimilarityImageResult,
    MediaCluster,
)


class ImageResponse(BaseResponse):
    sha1: str = Field(..., description="图像文件的 SHA1 哈希值")
    width: int = Field(..., description="图像的宽度，单位像素")
    height: int = Field(..., description="图像的高度，单位像素")
    extension: str = Field(..., description="图像文件的扩展名，不包含前导点（如 'jpg'）")
    blur_hash: str = Field(..., description="图像的 BlurHash 编码，可用于在加载时显示低质量占位符")
    file_size: int = Field(..., description="图像文件的大小，单位字节")
    file_name: str = Field(..., description="图像的原始文件名")
    mime_type: str = Field(..., description="图像的 MIME 类型（如 'image/jpeg'）")
    url: str = Field(..., description="图像的临时在线访问链接")
    sharpness_score: float = Field(..., description="图像的清晰度评分，值越高表示图像越清晰")
    resolution: ResolutionLevel = Field(..., description="图像的分辨率级别（如 'HD', '4K'）")

    @staticmethod
    def from_result(result: "ImageResult") -> "ImageResponse":
        response = ImageResponse(
            sha1=result.sha1,
            width=result.width,
            height=result.height,
            extension=result.extension,
            blur_hash=result.blur_hash,
            file_size=result.file_size,
            file_name=result.file_name,
            mime_type=result.mime_type,
            url=result.url,
            sharpness_score=result.sharpness_score,
            resolution=result.resolution,
        )
        return response


class VideoResponse(BaseResponse):
    sha1: str = Field(..., description="视频文件的 SHA1 哈希值")
    width: int = Field(..., description="视频的宽度，单位像素")
    height: int = Field(..., description="视频的高度，单位像素")
    duration: float = Field(..., description="视频的持续时间，单位秒")
    extension: str = Field(..., description="视频文件的扩展名，不包含前导点（如 'mp4'）")
    blur_hash: str = Field(..., description="视频封面图像的 BlurHash 编码")
    file_size: int = Field(..., description="视频文件的大小，单位字节")
    file_name: str = Field(..., description="视频的原始文件名")
    mime_type: str = Field(..., description="视频的 MIME 类型（如 'video/mp4'）")
    url: str = Field(..., description="视频的临时在线访问链接")
    cover_image: str = Field(..., description="视频封面图像的临时在线访问链接")
    bitrate: int = Field(..., description="视频的比特率，单位 kbps")
    frame_rate: float = Field(..., description="视频的帧率，单位 fps")
    frame_count: int = Field(..., description="视频的总帧数")
    codec: str = Field(..., description="视频的编码格式（如 'H.264'）")
    format: str = Field(..., description="视频的封装格式（如 'mp4'）")
    resolution: ResolutionLevel = Field(..., description="视频的分辨率级别（如 'HD', '4K'）")
    sharpness_score: float = Field(..., description="视频的清晰度评分，根据关键帧内容计算得出，越大越好")

    @staticmethod
    def from_result(result: "VideoResult") -> "VideoResponse":
        response = VideoResponse(
            sha1=result.sha1,
            width=result.width,
            height=result.height,
            duration=result.duration,
            extension=result.extension,
            blur_hash=result.blur_hash,
            file_size=result.file_size,
            file_name=result.file_name,
            mime_type=result.mime_type,
            url=result.url,
            cover_image=result.cover_image,
            bitrate=result.bitrate,
            frame_rate=result.frame_rate,
            frame_count=result.frame_count,
            codec=result.codec,
            format=result.format,
            resolution=result.resolution,
            sharpness_score=result.sharpness_score,
        )
        return response


class ImageMediaResponse(BaseResponse):
    id: str = Field(..., description="图片媒体的唯一标识符")
    type: Literal["image"] = Field(..., description="媒体类型，固定为 'image'")
    created_at: datetime = Field(..., description="图片媒体的创建时间")
    updated_at: datetime = Field(..., description="图片媒体的最近更新时间")
    trashed_at: Optional[datetime] = Field(default=None, description="移入回收站的时间")
    favorite_at: Optional[datetime] = Field(default=None, description="添加到收藏的时间")
    is_trashed: bool = Field(..., description="是否位于回收站")
    is_favorite: bool = Field(..., description="是否已被收藏")
    description: str = Field(default="", description="图片媒体的用户自定义描述，默认为空")
    image: ImageResponse = Field(..., description="图片媒体的详细图像信息")
    tags: List[EntityRef] = Field(..., description="与图片媒体关联的标签列表")
    groups: List[EntityRef] = Field(..., description="与图片媒体关联的相册列表")

    @staticmethod
    def from_result(result: "ImageMediaResult") -> "ImageMediaResponse":
        response = ImageMediaResponse(
            id=str(result.id),
            type=result.type,
            created_at=result.created_at,
            updated_at=result.updated_at,
            trashed_at=result.trashed_at,
            favorite_at=result.favorite_at,
            is_trashed=result.is_trashed,
            is_favorite=result.is_favorite,
            description=result.description,
            image=ImageResponse.from_result(result.image),
            tags=result.tags,
            groups=result.groups,
        )
        return response


class VideoMediaResponse(BaseResponse):
    id: str = Field(..., description="视频媒体的唯一标识符")
    type: Literal["video"] = Field(..., description="媒体类型，固定为 'video'")
    created_at: datetime = Field(..., description="视频媒体的创建时间")
    updated_at: datetime = Field(..., description="视频媒体的最近更新时间")
    trashed_at: Optional[datetime] = Field(default=None, description="移入回收站的时间")
    favorite_at: Optional[datetime] = Field(default=None, description="添加到收藏的时间")
    is_trashed: bool = Field(..., description="是否位于回收站")
    is_favorite: bool = Field(..., description="是否已被收藏")
    description: str = Field(default="", description="视频媒体的用户自定义描述，默认为空")
    video: VideoResponse = Field(..., description="视频媒体的详细视频信息")
    tags: List[EntityRef] = Field(..., description="与视频媒体关联的标签列表")
    groups: List[EntityRef] = Field(..., description="与视频媒体关联的相册列表")

    @staticmethod
    def from_result(result: "VideoMediaResult") -> "VideoMediaResponse":
        response = VideoMediaResponse(
            id=str(result.id),
            type=result.type,
            created_at=result.created_at,
            updated_at=result.updated_at,
            trashed_at=result.trashed_at,
            favorite_at=result.favorite_at,
            is_trashed=result.is_trashed,
            is_favorite=result.is_favorite,
            description=result.description,
            video=VideoResponse.from_result(result.video),
            tags=result.tags,
            groups=result.groups,
        )
        return response


class TagResponse(BaseResponse):
    id: int = Field(..., description="标签的唯一标识符")
    name: str = Field(..., description="标签的名称")
    created_at: datetime = Field(..., description="标签的创建时间")

    @staticmethod
    def from_result(result: "TagResult") -> "TagResponse":
        response = TagResponse(id=result.id, name=result.name, created_at=result.created_at)
        return response


class GroupResponse(BaseResponse):
    id: int = Field(..., description="分组的唯一标识符")
    name: str = Field(..., description="分组的名称")
    position: int = Field(..., description="分组的排序位置，数字越小排位越靠前")
    cover_id: Optional[int] = Field(
        ..., description="分组封面的媒体ID，可以是图片或视频的ID。如果为null，表示没有封面。"
    )
    description: str = Field(..., description="分组的详细描述")
    created_at: datetime = Field(..., description="分组的创建时间")
    updated_at: datetime = Field(..., description="分组的最近更新时间")

    @staticmethod
    def from_result(result: "GroupResult") -> "GroupResponse":
        response = GroupResponse(
            id=result.id,
            name=result.name,
            position=result.position,
            cover_id=result.cover_id,
            description=result.description,
            created_at=result.created_at,
            updated_at=result.updated_at,
        )
        return response


class TaskResponse(BaseResponse):
    id: int = Field(..., description="任务的唯一标识符")
    title: str = Field(..., description="任务的标题或简要描述")
    total: int = Field(..., description="任务需要处理的总量")
    fail: int = Field(..., description="任务处理失败的数量")
    success: int = Field(..., description="任务处理成功的数量")
    message: str = Field(..., description="任务的最新状态信息或进度描述")
    status: TaskStatus = Field(..., description="任务的当前状态（如进行中、完成、失败等）")
    created_at: datetime = Field(..., description="任务的创建时间")
    updated_at: datetime = Field(..., description="任务状态或进度的最后更新时间")

    @staticmethod
    def from_result(result: TaskResult) -> "TaskResponse":
        response = TaskResponse(
            id=result.id,
            title=result.title,
            total=result.total,
            fail=result.fail,
            success=result.success,
            message=result.message,
            status=result.status,
            created_at=result.created_at,
            updated_at=result.updated_at,
        )
        return response


class SchedulerTaskResponse(BaseResponse):
    id: str = Field(..., description="调度任务的唯一标识符")
    name: str = Field(..., description="调度任务的名称")
    trigger: str = Field(..., description="调度任务的触发器类型或表达式（如 'cron', 'interval'）")
    next_run_time: str = Field(..., description="调度任务的下一次运行时间（字符串格式）")
    pending: bool = Field(..., description="表示任务是否已调度但尚未运行")
    max_instances: int = Field(..., description="调度任务允许同时运行的最大实例数")
    is_paused: bool = Field(..., description="表示调度任务当前是否处于暂停状态")

    @staticmethod
    def from_result(result: "SchedulerTaskResult") -> "SchedulerTaskResponse":
        response = SchedulerTaskResponse(
            id=result.id,
            name=result.name,
            trigger=result.trigger,
            next_run_time=result.next_run_time,
            pending=result.pending,
            max_instances=result.max_instances,
            is_paused=result.is_paused,
        )
        return response


class SimilarityImageResponse(BaseResponse):
    rank: int = Field(..., description="在相似图片列表中的排名，从1开始")
    distance: float = Field(..., description="相似度距离，值越小表示越相似")
    media: ImageMediaResponse = Field(..., description="相似图片媒体的详细信息")

    @staticmethod
    def from_result(result: "SimilarityImageResult") -> "SimilarityImageResponse":
        return SimilarityImageResponse(
            rank=result.rank, distance=result.distance, media=ImageMediaResponse.from_result(result.media)
        )


class SimilarityVideoResponse(BaseResponse):
    rank: int = Field(..., description="在相似列表中的排名，从1开始")
    distance: float = Field(..., description="相似度距离，值越小表示越相似")
    media: VideoMediaResponse = Field(..., description="相似媒体的详细信息")

    @staticmethod
    def from_result(result: "SimilarityVideoResult") -> "SimilarityVideoResponse":
        return SimilarityVideoResponse(
            rank=result.rank, distance=result.distance, media=VideoMediaResponse.from_result(result.media)
        )


MediaResponse = Annotated[Union[ImageMediaResponse, VideoMediaResponse], Field(discriminator="type")]


class MediaClusterResponse(BaseResponse):
    id: int = Field(..., description="自增ID")
    type: MediaType = Field(..., description="媒体类型")
    algo: str = Field(..., description="算法：phash、vgg、resnet等")
    created_at: datetime = Field(..., description="入库时间")
    items: List[MediaResponse] = Field(..., description="媒体列表")
    count: int = Field(..., description="集合总数")

    @staticmethod
    def from_result(result: "MediaCluster") -> "MediaClusterResponse":
        items = []
        for item in result.items:
            if item.type == MediaType.IMAGE:
                items.append(ImageMediaResponse.from_result(item))
            elif item.type == MediaType.VIDEO:
                items.append(VideoMediaResponse.from_result(item))
            else:
                raise ValueError(f"Unsupported media type: {type(item)}")
        return MediaClusterResponse(
            id=result.id,
            type=result.type,
            algo=result.algo,
            count=result.count,
            created_at=result.created_at,
            items=items,
        )


class CursorMediaListResponse(BaseResponse):
    total: int = Field(..., description="所有数据总数")
    items: List[MediaResponse] = Field(..., description="当前页数据")
    next_cursor: Optional[str] = Field(..., description="查询下一页的游标")

    @staticmethod
    def from_result(result: "CursorMediaListResult") -> "CursorMediaListResponse":
        items = []
        for item in result.items:
            if item.type == MediaType.IMAGE:
                items.append(ImageMediaResponse.from_result(item))
            elif item.type == MediaType.VIDEO:
                items.append(VideoMediaResponse.from_result(item))
            else:
                raise ValueError(f"Unsupported media type: {type(item)}")
        return CursorMediaListResponse(
            items=items,
            total=result.total,
            next_cursor=str(result.next_cursor),
        )
