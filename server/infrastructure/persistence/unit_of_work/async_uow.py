from typing import Callable

from sqlalchemy.ext.asyncio import AsyncSession


class UnitOfWork:
    def __init__(self, session_factory: Callable[[], AsyncSession]):
        self.session: AsyncSession
        self._session_factory = session_factory

    async def __aenter__(self) -> "UnitOfWork":
        self.session = self._session_factory()
        return self

    async def __aexit__(self, exc_type, exc_value, traceback):
        if exc_type is None:
            await self.session.commit()
        else:
            await self.session.rollback()
        await self.session.close()
