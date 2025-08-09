from typing import Annotated
from litestar.params import Body
from litestar import get, patch, delete, Controller

from core import Dispatcher
from application.contracts.common import Pager
from application.contracts.queries import FavoriteMediaQuery
from interfaces.http.responses import MediaListResponse
from interfaces.http.requests.favorite import RemoveMediaFromFavoriteRequest, AddMediaToFavoriteRequest


class MediaFavoriteController(Controller):
    tags = ["Favorites"]
    path = "/media-favorites"

    @get("/", summary="收藏的媒体列表")
    async def get_favorite_media(self, query_dispatcher: Dispatcher, pager: Pager) -> MediaListResponse:
        result = await query_dispatcher.dispatch(FavoriteMediaQuery(pager=pager))
        return MediaListResponse.from_result(result)

    @patch("/", summary="添加媒体到收藏", status_code=204)
    async def mark_media_as_favorite(
        self, command_dispatcher: Dispatcher, data: Annotated[AddMediaToFavoriteRequest, Body()]
    ) -> None:
        await command_dispatcher.dispatch(data.into())

    @delete("/", summary="取消媒体收藏", status_code=204)
    async def unmark_media_as_favorite(
        self, command_dispatcher: Dispatcher, data: Annotated[RemoveMediaFromFavoriteRequest, Body()]
    ) -> None:
        await command_dispatcher.dispatch(data.into())
