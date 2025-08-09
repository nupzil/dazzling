from sqlalchemy.ext.asyncio import AsyncSession

from domain.entities import TaskEntity
from infrastructure.persistence.models import Task


class TaskRepository:

    @staticmethod
    async def insert(session: AsyncSession, entity: TaskEntity) -> TaskEntity:
        model = Task.from_entity(entity=entity)
        session.add(model)
        await session.flush()
        return model.to_entity()
