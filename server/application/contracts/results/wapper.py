from pydantic import Field, BaseModel

from application.contracts.common import PaginatedResult, ListResult
from application.contracts.results.task import TaskResult, SchedulerTaskResult
from application.contracts.results.tag import TagResult
from application.contracts.results.group import GroupResult
from application.contracts.results.media import (
    MediaResult,
    ImageMediaResult,
    VideoMediaResult,
    ImageResult,
    VideoResult,
)


class SimilarityImageResult(BaseModel):
    rank: int = Field(..., description="相似度排名")
    distance: float = Field(..., description="距离（相似度）")
    media: ImageMediaResult = Field(..., description="相似的图片媒体信息")


class SimilarityVideoResult(BaseModel):
    rank: int = Field(..., description="相似度排名")
    distance: float = Field(..., description="距离（相似度）")
    media: VideoMediaResult = Field(..., description="相似的视频媒体信息")


class TagListResult(ListResult[TagResult]):
    pass


class GroupListResult(ListResult[GroupResult]):
    pass


class MediaListResult(PaginatedResult[MediaResult]):
    pass


class ImageMediaListResult(PaginatedResult[ImageMediaResult]):
    pass


class VideoMediaListResult(PaginatedResult[VideoMediaResult]):
    pass


class ImageListResult(PaginatedResult[ImageResult]):
    pass


class VideoListResult(PaginatedResult[VideoResult]):
    pass


class TaskListResult(PaginatedResult[TaskResult]):
    pass


class SchedulerTaskListResult(ListResult[SchedulerTaskResult]):
    pass
