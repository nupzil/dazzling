from typing import Union, List, Tuple

from pydantic import Field, BaseModel


class MediaCountStats(BaseModel):
    total: int = Field(..., description="总数")
    images: int = Field(..., description="图片数")
    videos: int = Field(..., description="视频数")


class FileSizeStats(BaseModel):
    total: int = Field(..., description="总大小（byte）")
    images: int = Field(..., description="图片总大小（byte）")
    videos: int = Field(..., description="视频总大小（byte）")


class MediaStatsResult(BaseModel):
    count_stat: MediaCountStats = Field(..., description="媒体数量统计")
    file_size: FileSizeStats = Field(..., description="媒体占用空间统计")

    tag_count: int = Field(..., description="标签总数")
    group_count: int = Field(..., description="分组总数")

    trash_count: int = Field(..., description="垃圾箱中的媒体数量")
    favorite_count: MediaCountStats = Field(..., description="收藏媒体统计")


class MediaStatDistributions(BaseModel):
    tag_usage_distribution: List[Tuple[str, int]]
    image_format_distribution: List[Tuple[str, int]]
    video_codec_distribution: List[Tuple[str, int]]
    video_format_distribution: List[Tuple[str, int]]
    video_fps_distribution: List[Tuple[str, int]]
    image_resolution_distribution: List[Tuple[str, int]]
    video_resolution_distribution: List[Tuple[str, int]]


class DataBucket(BaseModel):
    bucket_id: int  # 第几个桶（从1开始）
    min_value: float  # 桶下限（如: 102.0 秒）
    max_value: float  # 桶上限（如: 123.0 秒）
    count: int  # 落入此桶的数据量
    label: str  # 显示给前端的标签，如 "1–2分钟" 或 "200MB–300MB"
    # unit: str  # 单位，例如 'MB'、'秒'、'分钟'


class MediaStatsResult2(BaseModel):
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

    video_size_distribution: List[DataBucket] = Field(..., description="视频文件大小分布（对数桶）")
    video_duration_distribution: List[DataBucket] = Field(..., description="视频时长分布（对数桶）")


class MediaCategoryStats(BaseModel):
    count: int = Field(..., description="数目")
    total_size: int = Field(..., description="占用磁盘空间大小 bit")


class MediaLibraryStatisticsResult(BaseModel):

    images: MediaCategoryStats = Field(..., description="全部图片的占用数据")
    videos: MediaCategoryStats = Field(..., description="全部视频的占用数据")

    trash_count: int = Field(..., description="回收站媒体数目")
    untagged_count: int = Field(..., description="未设置标签的媒体数目")
    favorite_count: int = Field(..., description="个人收藏中的媒体数目")
    total_library_size: int = Field(..., description="全部媒体占据的磁盘空间大小")
