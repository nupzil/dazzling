from typing import List, Tuple, Union

from pydantic import Field

from application.contracts.results.statistics import MediaCountStats, FileSizeStats, MediaStatsResult, MediaStatsResult2
from interfaces.http.responses.base import BaseResponse


class MediaCountStatsResponse(BaseResponse):
    total: int = Field(..., description="所有媒体的总数量")
    images: int = Field(..., description="图片媒体的总数量")
    videos: int = Field(..., description="视频媒体的总数量")

    @staticmethod
    def from_result(result: "MediaCountStats") -> "MediaCountStatsResponse":
        response = MediaCountStatsResponse(total=result.total, images=result.images, videos=result.videos)
        return response


class FileSizeStatsResponse(BaseResponse):
    total: int = Field(..., description="所有媒体文件占用的总存储空间，单位字节")
    images: int = Field(..., description="所有图片文件占用的总存储空间，单位字节")
    videos: int = Field(..., description="所有视频文件占用的总存储空间，单位字节")

    @staticmethod
    def from_result(result: "FileSizeStats") -> "FileSizeStatsResponse":
        response = FileSizeStatsResponse(total=result.total, images=result.images, videos=result.videos)
        return response


class DataBucketResponse(BaseResponse):
    bucket_id: int
    min_value: float
    max_value: float
    count: int
    label: str
    # unit: str


class MediaStatsResponse(BaseResponse):
    disk_available: int = Field(..., description="宿主机磁盘可用空间（字节）")
    tag_count: int = Field(..., description="标签总数")
    group_count: int = Field(..., description="分组总数")
    trash_count: int = Field(..., description="回收站中的媒体数量")

    total_image_size: int = Field(..., description="图片总大小（字节）")
    total_video_size: int = Field(..., description="视频总大小（字节）")

    image_feature_size: int = Field(..., description="图片特征数据占用空间（字节）")
    video_feature_size: int = Field(..., description="视频特征数据占用空间（字节）")

    total_image_count: int = Field(..., description="图片总数")
    total_video_count: int = Field(..., description="视频总数")

    favorite_image_count: int = Field(..., description="被收藏的图片数量")
    favorite_video_count: int = Field(..., description="被收藏的视频数量")

    ungrouped_media_count: int = Field(..., description="未分组的媒体数量")
    untagged_media_count: int = Field(..., description="未打标签的媒体数量")
    ungrouped_and_untagged_count: int = Field(..., description="未分组且未打标签的媒体数量")

    new_images_last_7_days: int = Field(..., description="近7天新增的图片数量")
    new_videos_last_7_days: int = Field(..., description="近7天新增的视频数量")

    avg_image_size: float = Field(..., description="平均图片大小（字节）")
    avg_video_size: float = Field(..., description="平均视频大小（字节）")
    avg_video_duration: float = Field(..., description="平均视频时长（秒）")

    tag_usage_distribution: List[Tuple[str, int]] = Field(..., description="标签使用频率分布")
    image_format_distribution: List[Tuple[str, int]] = Field(..., description="图片格式分布")

    video_codec_distribution: List[Tuple[str, int]] = Field(..., description="视频编码分布")
    video_format_distribution: List[Tuple[str, int]] = Field(..., description="视频格式分布")
    video_fps_distribution: List[Tuple[str, int]] = Field(..., description="视频帧率分布（分组及数量）")

    image_resolution_distribution: List[Tuple[str, int]] = Field(..., description="图片分辨率分布（分组及数量）")
    video_resolution_distribution: List[Tuple[str, int]] = Field(..., description="视频分辨率分布（分组及数量）")

    video_size_distribution: List[DataBucketResponse] = Field(..., description="视频文件大小分布（对数桶）")
    video_duration_distribution: List[DataBucketResponse] = Field(..., description="视频时长分布（对数桶）")

    @classmethod
    def from_result(cls, result: "MediaStatsResult2") -> "MediaStatsResponse":
        data = result.dict()
        data.pop("video_size_distribution", None)
        data.pop("video_duration_distribution", None)
        return cls(
            **data,
            video_size_distribution=[DataBucketResponse(**b.dict()) for b in result.video_size_distribution],
            video_duration_distribution=[DataBucketResponse(**b.dict()) for b in result.video_duration_distribution],
        )
