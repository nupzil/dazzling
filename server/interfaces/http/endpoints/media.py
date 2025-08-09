from typing import Annotated, Optional
from litestar.params import Body, Parameter
from litestar import get, put, patch, post, Controller, delete

from application.contracts.queries.core import MediaDetailQuery
from application.contracts.queries.media import UntaggedMediaQuery
from core import Dispatcher
from application.contracts.queries import MediaTagQuery
from interfaces.http.responses import TagListResponse, MediaListResponse, ImageMediaListResponse, VideoMediaListResponse
from interfaces.http.requests.media import (
    MediaRequest,
    ImageMediaRequest,
    VideoMediaRequest,
    RemoveTagsFromMediaRequest,
    AddTagsToMediaRequest,
    SetTagsToMediaRequest,
    UpdateMediaRequest,
    DeleteMediaRequest,
    SetGroupsToMediaRequest,
    AddTagsToMediasRequest,
    AddGroupsToMediasRequest,
    MoveMediaBetweenTagsRequest,
    MoveMediaBetweenGroupsRequest,
)
from interfaces.http.responses.resoures import (
    MediaResponse,
    ImageMediaResponse,
    VideoMediaResponse,
    CursorMediaListResponse,
)
from shared.enums import MediaType


class MediaController(Controller):
    path = "/medias"
    tags = ["Medias"]

    @post("/query", summary="查询媒体列表")
    async def query_medias(
        self, query_dispatcher: Dispatcher, data: Annotated[MediaRequest, Body()]
    ) -> MediaListResponse:
        result = await query_dispatcher.dispatch(data.into())
        return MediaListResponse.from_result(result)

    @post("/images/query", summary="查询图片列表")
    async def query_images(
        self, query_dispatcher: Dispatcher, data: Annotated[ImageMediaRequest, Body()]
    ) -> ImageMediaListResponse:
        result = await query_dispatcher.dispatch(data.into())
        return ImageMediaListResponse.from_result(result)

    @post("/videos/query", summary="查询视频列表")
    async def query_videos(
        self, query_dispatcher: Dispatcher, data: Annotated[VideoMediaRequest, Body()]
    ) -> VideoMediaListResponse:
        result = await query_dispatcher.dispatch(data.into())
        return VideoMediaListResponse.from_result(result)

    @get("/untagged", summary="获取指定媒体的详细信息")
    async def query_untagged_media(
        self,
        limit: Annotated[int, Parameter(default=5, description="分页数目")],
        last_id: Annotated[Optional[str], Parameter(query="cursor", description="分页游标")],
        query_dispatcher: Dispatcher,
    ) -> CursorMediaListResponse:
        result = await query_dispatcher.dispatch(UntaggedMediaQuery(limit=limit, last_id=int(last_id or "0")))
        return CursorMediaListResponse.from_result(result)

    @get("/{media_id:int}", summary="获取指定媒体的详细信息")
    async def get_media_details(self, media_id: int, query_dispatcher: Dispatcher) -> MediaResponse:
        result = await query_dispatcher.dispatch(MediaDetailQuery(media_id=media_id))
        if result.type == MediaType.IMAGE:
            return ImageMediaResponse.from_result(result)
        elif result.type == MediaType.VIDEO:
            return VideoMediaResponse.from_result(result)
        else:
            raise NotImplemented

    @get("/{media_id:int}/tags", summary="获取指定媒体的所有标签")
    async def get_media_tags(self, media_id: int, query_dispatcher: Dispatcher) -> TagListResponse:
        result = await query_dispatcher.dispatch(MediaTagQuery(media_id=media_id))
        return TagListResponse.from_result(result)

    @delete("/", summary="删除图片（真的删除，不是移动到回收站哦）", status_code=204)
    async def real_delete_media_by_id(
        self, command_dispatcher: Dispatcher, data: Annotated[DeleteMediaRequest, Body()]
    ) -> None:
        await command_dispatcher.dispatch(data.into())

    @patch("/{media_id:int}", summary="修改媒体信息", status_code=204)
    async def update_media(
        self,
        media_id: int,
        command_dispatcher: Dispatcher,
        data: Annotated[UpdateMediaRequest, Body()],
    ) -> None:
        await command_dispatcher.dispatch(data.into(media_id))

    @put("/{media_id:int}/tags", summary="设置媒体标签（覆盖式）", status_code=204)
    async def set_media_tags(
        self,
        media_id: int,
        command_dispatcher: Dispatcher,
        data: Annotated[SetTagsToMediaRequest, Body()],
    ) -> None:
        await command_dispatcher.dispatch(data.into(media_id))

    @patch("/{media_id:int}/tags/add", summary="为媒体添加标签", status_code=204)
    async def add_media_tags(
        self,
        media_id: int,
        command_dispatcher: Dispatcher,
        data: Annotated[AddTagsToMediaRequest, Body()],
    ) -> None:
        await command_dispatcher.dispatch(data.into(media_id))

    @patch("/{media_id:int}/tags/remove", summary="从媒体删除标签", status_code=204)
    async def remove_media_tags(
        self,
        media_id: int,
        command_dispatcher: Dispatcher,
        data: Annotated[RemoveTagsFromMediaRequest, Body()],
    ) -> None:
        await command_dispatcher.dispatch(data.into(media_id))

    @put("/{media_id:int}/groups", summary="设置媒体分组（覆盖式）", status_code=204)
    async def set_media_groups(
        self,
        media_id: int,
        command_dispatcher: Dispatcher,
        data: Annotated[SetGroupsToMediaRequest, Body()],
    ) -> None:
        await command_dispatcher.dispatch(data.into(media_id))

    @patch("/tags/add", summary="批量添加标签", status_code=204)
    async def bulk_add_tags(
        self, command_dispatcher: Dispatcher, data: Annotated[AddTagsToMediasRequest, Body()]
    ) -> None:
        await command_dispatcher.dispatch(data.into())

    @patch("/groups/add", summary="批量添加分组", status_code=204)
    async def bulk_add_groups(
        self, command_dispatcher: Dispatcher, data: Annotated[AddGroupsToMediasRequest, Body()]
    ) -> None:
        await command_dispatcher.dispatch(data.into())

    @post("/move-between-tags", summary="批量将一些媒体从一个标签移动到另一个标签", status_code=204)
    async def move_media_between_tags(
        self, command_dispatcher: Dispatcher, data: Annotated[MoveMediaBetweenTagsRequest, Body()]
    ) -> None:
        await command_dispatcher.dispatch(data.into())

    @post("/move-between-groups", summary="批量将一些媒体从一个分组移动到另一个分组", status_code=204)
    async def move_media_between_groups(
        self, command_dispatcher: Dispatcher, data: Annotated[MoveMediaBetweenGroupsRequest, Body()]
    ) -> None:
        await command_dispatcher.dispatch(data.into())
