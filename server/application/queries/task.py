from typing import Optional
from dataclasses import dataclass
from sqlalchemy import select, func

from shared.exceptions import NotFoundError
from core import register_query_handler, HandlerProtocol
from infrastructure.persistence.models import Task
from infrastructure.scheduler import SchedulerService
from infrastructure.persistence.unit_of_work import UnitOfWorkFactory
from application.contracts.queries import TaskQuery, TaskProgressQuery, SchedulerTaskQuery
from application.contracts.results import TaskResult, TaskListResult, SchedulerTaskListResult, SchedulerTaskResult


@register_query_handler(TaskQuery)
@dataclass
class TaskListQueryHandler(HandlerProtocol):
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, query: TaskQuery) -> TaskListResult:
        async with self.unit_of_work_factory.create() as uow:
            filters = []
            if query.status:
                filters.append(Task.status.in_(query.status))  # type:ignore

            stmt = (
                select(Task)
                .filter(*filters)
                .order_by(Task.id.desc())
                .offset(query.pager.get_offset())
                .limit(query.pager.get_limit())
            )
            count_stmt = select(func.count()).select_from(Task).filter(*filters)
            list_task = await uow.session.execute(stmt)
            total_task = await uow.session.execute(count_stmt)

            total = total_task.scalar_one()
            items = [TaskResult.from_model(v) for v in list_task.scalars().all()]
            return TaskListResult.from_list(items=items, total=total, pager=query.pager)


@register_query_handler(TaskProgressQuery)
@dataclass
class TaskProgressQueryHandler(HandlerProtocol):
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, query: TaskProgressQuery) -> TaskResult:
        async with self.unit_of_work_factory.create() as uow:
            stmt = select(Task).filter(Task.id == query.task_id)
            result: Optional[Task] = (await uow.session.execute(stmt)).scalar_one_or_none()
            if not result:
                raise NotFoundError(f"找不到对应的任务进度信息 {query.task_id}")
            return TaskResult.from_model(result)


@register_query_handler(SchedulerTaskQuery)
@dataclass
class SchedulerTaskQueryHandler(HandlerProtocol):
    scheduler_service: SchedulerService

    async def handle(self, query: SchedulerTaskQuery) -> SchedulerTaskListResult:
        jobs = self.scheduler_service.get_all_tasks()
        tasks = [SchedulerTaskResult.from_dict(job) for job in jobs]
        return SchedulerTaskListResult.from_list(items=tasks)
