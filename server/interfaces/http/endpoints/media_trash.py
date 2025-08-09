from typing import Annotated
from litestar.params import Body
from litestar import get, patch, delete, Controller

from application.contracts.commands.media import RestoreAllTrashCommand
from core import Dispatcher
from application.contracts.common import Pager
from application.contracts.queries import TrashMediaQuery
from application.contracts.commands import DeleteAllTrashCommand
from interfaces.http.responses import MediaListResponse
from interfaces.http.requests.media_trash import MoveToTrashRequest, RestoreTrashItemsRequest, DeleteTrashItemsRequest


class MediaTrashController(Controller):
    tags = ["Trash"]
    path = "/media-trash"

    @get("/", summary="获取回收站中的媒体")
    async def get_trashed_media(self, pager: Pager, query_dispatcher: Dispatcher) -> MediaListResponse:
        result = await query_dispatcher.dispatch(TrashMediaQuery(pager=pager))
        return MediaListResponse.from_result(result)

    @delete("/", summary="移动至回收站（软删）", status_code=204)
    async def mark_media_as_trashed(
        self, command_dispatcher: Dispatcher, data: Annotated[MoveToTrashRequest, Body()]
    ) -> None:
        await command_dispatcher.dispatch(data.into())

    @patch("/restore", summary="还原所有媒体", status_code=204)
    async def restore_all_trashed_media(self, command_dispatcher: Dispatcher) -> None:
        await command_dispatcher.dispatch(RestoreAllTrashCommand())

    @delete("/clean", summary="清空回收站", status_code=204)
    async def clean_all_trashed_media(self, command_dispatcher: Dispatcher) -> None:
        await command_dispatcher.dispatch(DeleteAllTrashCommand())

    @patch("/restore/selected", summary="还原选中的媒体", status_code=204)
    async def restore_selected_trashed_media(
        self, command_dispatcher: Dispatcher, data: Annotated[RestoreTrashItemsRequest, Body()]
    ) -> None:
        await command_dispatcher.dispatch(data.into())

    @delete("/clean/selected", summary="清除选中的媒体", status_code=204)
    async def clean_selected_trashed_media(
        self, command_dispatcher: Dispatcher, data: Annotated[DeleteTrashItemsRequest, Body()]
    ) -> None:
        await command_dispatcher.dispatch(data.into())
