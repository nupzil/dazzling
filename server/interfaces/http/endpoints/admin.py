from typing import Annotated

from litestar import post, get, Controller
from litestar.params import Body

from core import Dispatcher
from application.contracts.queries import SchedulerTaskQuery
from interfaces.http.requests.admin import FindSimilarClusterRequest
from interfaces.http.responses import SchedulerTaskResponse, ListResponse
from application.contracts.commands import ImportMediaCommand, StartupImportQueueConsumeCommand


class AdminController(Controller):
    path = "/admin"
    tags = ["Admin"]

    @post("/medias/imports", summary="从服务器目录导入媒体")
    async def import_medias(self, command_dispatcher: Dispatcher) -> dict[str, int]:
        return await command_dispatcher.dispatch(ImportMediaCommand())

    @post("/medias/imports/trigger", summary="触发导入任务消费", status_code=204)
    async def trigger_import_queue_consume(self, command_dispatcher: Dispatcher) -> None:
        await command_dispatcher.dispatch(StartupImportQueueConsumeCommand())

    @get("/tasks/schedules", summary="获取定时任务列表")
    async def get_scheduled_tasks(self, query_dispatcher: Dispatcher) -> ListResponse[SchedulerTaskResponse]:
        result = await query_dispatcher.dispatch(SchedulerTaskQuery())
        return ListResponse(
            total=result.total,
            items=[SchedulerTaskResponse.from_result(item) for item in result.items],
        )

    @post("/similar-cluster", summary="触发计算相似图集", status_code=204)
    async def get_scheduled_tasks(
        self, data: Annotated[FindSimilarClusterRequest, Body()], command_dispatcher: Dispatcher
    ) -> None:
        await command_dispatcher.dispatch(data.into())
