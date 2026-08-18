from abc import ABC, abstractmethod

from domain.entities import TaskEntity


class ITaskRepository(ABC):

    @abstractmethod
    async def insert(self, session, entity: TaskEntity) -> TaskEntity: ...

    @abstractmethod
    def mark_processing(self, task_id: int, *, message: str): ...

    @abstractmethod
    def update_progress(self, task_id: int, *, message: str, success_count: int = 0, fail_count: int = 0) -> bool: ...
