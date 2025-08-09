from typing import Callable
from sqlalchemy.ext.asyncio import AsyncSession

from .async_uow import UnitOfWork


class UnitOfWorkFactory:
    def __init__(self, session_factory: Callable[[], AsyncSession]):
        self._session_factory = session_factory

    def create(self) -> UnitOfWork:
        return UnitOfWork(self._session_factory)
