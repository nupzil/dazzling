from typing import List

from interfaces.http.responses.base import ListResponse, PaginatedResponse
from application.contracts.results import (
    TaskListResult,
    SchedulerTaskListResult,
    ImageListResult,
    VideoListResult,
    MediaListResult,
    ImageMediaListResult,
    VideoMediaListResult,
    ImageMediaResult,
    VideoMediaResult,
    GroupStatsResult,
    TagStatsResult,
)
from interfaces.http.responses.group import GroupStatsResponse
from interfaces.http.responses.resoures import (
    TaskResponse,
    SchedulerTaskResponse,
    ImageResponse,
    VideoResponse,
    VideoMediaResponse,
    ImageMediaResponse,
    MediaResponse,
)
from interfaces.http.responses.tag import TagStatsResponse


class TagListResponse(ListResponse[TagStatsResponse]):
    @staticmethod
    def from_result(result: List[TagStatsResult]) -> "TagListResponse":
        return TagListResponse(items=[TagStatsResponse.from_result(item) for item in result], total=len(result))


class GroupListResponse(ListResponse[GroupStatsResponse]):
    @staticmethod
    def from_result(result: List[GroupStatsResult]) -> "GroupListResponse":
        return GroupListResponse(items=[GroupStatsResponse.from_result(item) for item in result], total=len(result))


class SchedulerTaskListResponse(ListResponse[SchedulerTaskResponse]):
    @staticmethod
    def from_result(result: "SchedulerTaskListResult") -> "SchedulerTaskListResponse":
        return SchedulerTaskListResponse(
            items=[SchedulerTaskResponse.from_result(item) for item in result.items], total=result.total
        )


class MediaListResponse(PaginatedResponse[MediaResponse]):
    @staticmethod
    def from_result(result: "MediaListResult") -> "MediaListResponse":
        converted_items = []
        for item in result.items:
            if isinstance(item, ImageMediaResult):
                converted_items.append(ImageMediaResponse.from_result(item))
            elif isinstance(item, VideoMediaResult):
                converted_items.append(VideoMediaResponse.from_result(item))

        return MediaListResponse(
            items=converted_items, page=result.page, page_size=result.page_size, total_items=result.total_items
        )


class ImageMediaListResponse(PaginatedResponse[ImageMediaResponse]):
    @staticmethod
    def from_result(result: "ImageMediaListResult") -> "ImageMediaListResponse":
        return ImageMediaListResponse(
            items=[ImageMediaResponse.from_result(item) for item in result.items],
            page=result.page,
            page_size=result.page_size,
            total_items=result.total_items,
        )


class VideoMediaListResponse(PaginatedResponse[VideoMediaResponse]):
    @staticmethod
    def from_result(result: "VideoMediaListResult") -> "VideoMediaListResponse":
        return VideoMediaListResponse(
            items=[VideoMediaResponse.from_result(item) for item in result.items],
            page=result.page,
            page_size=result.page_size,
            total_items=result.total_items,
        )


class ImageListResponse(PaginatedResponse[ImageResponse]):
    @staticmethod
    def from_result(result: "ImageListResult") -> "ImageListResponse":
        return ImageListResponse(
            items=[ImageResponse.from_result(item) for item in result.items],
            page=result.page,
            page_size=result.page_size,
            total_items=result.total_items,
        )


class VideoListResponse(PaginatedResponse[VideoResponse]):
    @staticmethod
    def from_result(result: "VideoListResult") -> "VideoListResponse":
        return VideoListResponse(
            items=[VideoResponse.from_result(item) for item in result.items],
            page=result.page,
            page_size=result.page_size,
            total_items=result.total_items,
        )


class TaskListResponse(PaginatedResponse[TaskResponse]):
    @staticmethod
    def from_result(result: "TaskListResult") -> "TaskListResponse":
        return TaskListResponse(
            items=[TaskResponse.from_result(item) for item in result.items],
            page=result.page,
            page_size=result.page_size,
            total_items=result.total_items,
        )
