from typing import Annotated
from litestar.params import Body
from litestar import get, patch, delete, post, Controller

import shared.enums
from core import Dispatcher
from application.contracts.common import Pager
from application.contracts.commands import DeleteTagsCommand
from application.contracts.queries import ListTagQuery, MediaQuery
from interfaces.http.responses import MediaListResponse, TagListResponse, ImageMediaListResponse, VideoMediaListResponse
from interfaces.http.requests.tag import (
    MergeTagsRequest,
    CreateTagRequest,
    UpdateTagRequest,
)
from interfaces.http.requests.media import DetachTagsFromMediaRequest


class MediaTagController(Controller):
    tags = ["Tags"]
    path = "/media-tags"

    @get("/", summary="获取所有标签")
    async def get_all_media_tags(self, query_dispatcher: Dispatcher) -> TagListResponse:
        result = await query_dispatcher.dispatch(ListTagQuery())
        return TagListResponse.from_result(result)

    @get("/{tag_id:int}/medias", summary="获取指定标签下的媒体")
    async def get_media_by_tag_id(
        self,
        tag_id: int,
        pager: Pager,
        query_dispatcher: Dispatcher,
    ) -> MediaListResponse:
        result = await query_dispatcher.dispatch(
            MediaQuery(
                pager=pager,
                tags=[tag_id],
            )
        )
        return MediaListResponse.from_result(result)

    @get("/{tag_id:int}/images", summary="获取指定标签下的图片")
    async def get_images_by_tag_id(
        self,
        tag_id: int,
        pager: Pager,
        query_dispatcher: Dispatcher,
    ) -> ImageMediaListResponse:
        result = await query_dispatcher.dispatch(
            MediaQuery(
                pager=pager,
                tags=[tag_id],
                type=[shared.enums.MediaType.IMAGE],
            )
        )
        return ImageMediaListResponse.from_result(result)

    @get("/{tag_id:int}/videos", summary="获取指定标签下的视频")
    async def get_videos_by_tag_id(
        self,
        tag_id: int,
        pager: Pager,
        query_dispatcher: Dispatcher,
    ) -> VideoMediaListResponse:
        result = await query_dispatcher.dispatch(
            MediaQuery(
                pager=pager,
                tags=[tag_id],
                type=[shared.enums.MediaType.VIDEO],
            )
        )
        return VideoMediaListResponse.from_result(result)

    @post("/", summary="新增标签", status_code=204)
    async def create_media_tag(
        self,
        command_dispatcher: Dispatcher,
        data: Annotated[CreateTagRequest, Body()],
    ) -> None:
        await command_dispatcher.dispatch(data.into())

    @post("/merge", summary="标签合并", status_code=204)
    async def merge_media_tags(
        self,
        command_dispatcher: Dispatcher,
        data: Annotated[MergeTagsRequest, Body()],
    ) -> None:
        await command_dispatcher.dispatch(data.into())

    @patch("/{tag_id:int}", summary="重命名标签", status_code=204)
    async def rename_media_tag(
        self,
        tag_id: int,
        command_dispatcher: Dispatcher,
        data: Annotated[UpdateTagRequest, Body()],
    ) -> None:
        await command_dispatcher.dispatch(data.into(tag_id=tag_id))

    @delete("/{tag_id:int}", summary="删除标签", status_code=204)
    async def delete_media_tag(self, tag_id: int, command_dispatcher: Dispatcher) -> None:
        await command_dispatcher.dispatch(DeleteTagsCommand(tag_ids=[tag_id]))

    @post("/{tag_id:int}/media/remove", summary="批量移除媒体的这个标签", status_code=204)
    async def remove_media_from_tag(
        self, tag_id: int, command_dispatcher: Dispatcher, data: Annotated[DetachTagsFromMediaRequest, Body()]
    ) -> None:
        await command_dispatcher.dispatch(data.into(tag_id=tag_id))
