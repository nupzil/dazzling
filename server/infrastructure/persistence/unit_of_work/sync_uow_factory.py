from typing import Callable
from sqlalchemy.orm import Session

from .sync_uow import SyncUnitOfWork


class SyncUnitOfWorkFactory:
    def __init__(self, session_factory: Callable[[], Session]):
        self._session_factory = session_factory

    def create(self) -> SyncUnitOfWork:
        return SyncUnitOfWork(self._session_factory)
