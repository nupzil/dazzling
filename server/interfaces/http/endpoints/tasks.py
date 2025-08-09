from typing import List, Annotated, Optional

from litestar import get, Controller
from litestar.params import Parameter

from shared.enums import TaskStatus
from core import Dispatcher
from application.contracts.common import Pager
from application.contracts.queries import TaskQuery, TaskProgressQuery
from interfaces.http.responses import TaskListResponse, TaskResponse


class TaskController(Controller):
    path = "/tasks"
    tags = ["Tasks"]

    @get("/progress", summary="获取全部任务进度")
    async def get_all_task_progress(
        self,
        pager: Pager,
        query_dispatcher: Dispatcher,
        status: Annotated[Optional[List[TaskStatus]], Parameter(default=None, description="任务状态枚举值")],
    ) -> TaskListResponse:
        result = await query_dispatcher.dispatch(TaskQuery(status=status, pager=pager))
        return TaskListResponse.from_result(result)

    @get("/progress/{task_id:int}", summary="获取某个任务的进度")
    async def get_task_progress_by_id(self, task_id: int, query_dispatcher: Dispatcher) -> TaskResponse:
        result = await query_dispatcher.dispatch(TaskProgressQuery(task_id=task_id))
        return TaskResponse.from_result(result)
