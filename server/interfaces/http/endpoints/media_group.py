from typing import Annotated
from litestar.params import Body, Parameter
from litestar import get, patch, delete, post, Controller

from core import Dispatcher
from application.contracts.queries import GroupQuery
from application.contracts.commands import DeleteGroupCommand, EmptyGroupCommand
from interfaces.http.responses import MediaListResponse
from interfaces.http.requests.media_group import (
    GroupMediaReqeust,
    UpdateGroupRequest,
    CreateGroupRequest,
    AddMediaToGroupRequest,
    RemoveMediaFromGroupRequest,
    ReorderGroupRequest,
    ReorderGroupMediaRequest,
)
from interfaces.http.responses.list import GroupListResponse


class MediaGroupController(Controller):
    path = "/media-groups"
    tags = ["Groups"]

    @get("/", summary="获取所有分组")
    async def get_all_media_groups(
        self,
        query_dispatcher: Dispatcher,
        order_desc: Annotated[bool, Parameter(query="orderDesc", description="是否倒序返回")] = False,
    ) -> GroupListResponse:
        result = await query_dispatcher.dispatch(GroupQuery(order_desc=order_desc))
        return GroupListResponse.from_result(result)

    @post("/{group_id:int}/medias", summary="获取指定分组下的媒体")
    async def get_media_in_group(
        self, group_id: int, query_dispatcher: Dispatcher, data: Annotated[GroupMediaReqeust, Body()]
    ) -> MediaListResponse:
        result = await query_dispatcher.dispatch(data.into(group_id=group_id))
        return MediaListResponse.from_result(result)

    @post("/", summary="新增分组", status_code=204)
    async def create_media_group(
        self, command_dispatcher: Dispatcher, data: Annotated[CreateGroupRequest, Body()]
    ) -> None:
        await command_dispatcher.dispatch(data.into())

    @patch("/{group_id:int}", summary="修改分组信息", status_code=204)
    async def update_media_group(
        self, group_id: int, command_dispatcher: Dispatcher, data: Annotated[UpdateGroupRequest, Body()]
    ) -> None:
        return await command_dispatcher.dispatch(data.into(group_id=group_id))

    @delete("/{group_id:int}", summary="删除分组", status_code=204)
    async def delete_media_group(self, group_id: int, command_dispatcher: Dispatcher) -> None:
        await command_dispatcher.dispatch(DeleteGroupCommand(group_id=group_id))

    @delete("/{group_id:int}/media", summary="清空分组内容", status_code=204)
    async def clear_group_media(self, group_id: int, command_dispatcher: Dispatcher) -> None:
        await command_dispatcher.dispatch(EmptyGroupCommand(group_id=group_id))

    @post("/{group_id:int}/media/add", summary="将媒体添加到分组", status_code=204)
    async def add_media_to_group(
        self, group_id: int, command_dispatcher: Dispatcher, data: Annotated[AddMediaToGroupRequest, Body()]
    ) -> None:
        await command_dispatcher.dispatch(data.into(group_id=group_id))

    @post("/{group_id:int}/media/remove", summary="从分组中移除媒体", status_code=204)
    async def remove_media_from_group(
        self, group_id: int, command_dispatcher: Dispatcher, data: Annotated[RemoveMediaFromGroupRequest, Body()]
    ) -> None:
        await command_dispatcher.dispatch(data.into(group_id=group_id))

    @patch("/sort", summary="分组排序", status_code=204)
    async def reorder_group_media(
        self, command_dispatcher: Dispatcher, data: Annotated[ReorderGroupRequest, Body()]
    ) -> None:
        await command_dispatcher.dispatch(data.into())

    @patch("{group_id:int}/medias/sort", summary="组内媒体排序", status_code=204)
    async def reorder_media_groups(
        self, group_id: int, command_dispatcher: Dispatcher, data: Annotated[ReorderGroupMediaRequest, Body()]
    ) -> None:
        await command_dispatcher.dispatch(data.into(group_id=group_id))
