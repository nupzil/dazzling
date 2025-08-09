from litestar import get, Controller

from core import Dispatcher
from application.contracts.queries.tag import MediaStatsQuery
from interfaces.http.responses import MediaStatsResponse


class StatisticsController(Controller):
    path = "/statistics"
    tags = ["Statistics"]

    @get("/medias", summary="获取媒体统计信息")
    async def get_media_statistics(self, query_dispatcher: Dispatcher) -> MediaStatsResponse:
        result = await query_dispatcher.dispatch(MediaStatsQuery())
        return MediaStatsResponse.from_result(result)
