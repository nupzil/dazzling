from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update

from domain.entities import TaskEntity
from domain.repositories.task_repo import ITaskRepository
from infrastructure.persistence.models import Task
from infrastructure.persistence.unit_of_work import SyncUnitOfWorkFactory
from shared.enums import TaskStatus


class TaskRepository(ITaskRepository):
    def __init__(self, uow_factory: SyncUnitOfWorkFactory):
        self.uow_factory = uow_factory

    def mark_processing(self, task_id: int, *, message: str):
        with self.uow_factory.create() as uow:
            stmt = update(Task).where(Task.id == task_id).values(status=TaskStatus.PROCESSING, message=message)
            uow.session.execute(stmt)

    def update_progress(self, task_id: int, *, message: str, success_count: int = 0, fail_count: int = 0) -> bool:
        if success_count == 0 and fail_count == 0:
            return False
        with self.uow_factory.create() as uow:
            stmt = select(Task).where(Task.id == task_id).with_for_update()
            result: Task = uow.session.execute(stmt).scalar_one_or_none()
            if result is None:
                return False

            # 不能直接在 Model 上修改
            entity = result.to_entity()

            # 计算最新状态
            entity.message = message
            entity.add_fail(fail_count) if fail_count > 0 else None
            entity.add_success(success_count) if success_count > 0 else None

            stmt = (
                update(Task)
                .where(Task.id == task_id)
                .values(
                    status=entity.status,
                    message=entity.message,
                    fail=Task.fail + fail_count,
                    success=Task.success + success_count,
                )
            )
            uow.session.execute(stmt)
            return True

    async def insert(self, session: AsyncSession, entity: TaskEntity) -> TaskEntity:
        model = Task.from_entity(entity=entity)
        session.add(model)
        await session.flush()
        return model.to_entity()
