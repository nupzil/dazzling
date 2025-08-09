import abc
from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession

from domain.entities import TagEntity
from domain.value_objects import TagIdentifier


class TagRepo(abc.ABC):
    @abc.abstractmethod
    async def exists(self, session: AsyncSession, *, identifier: TagIdentifier) -> bool: ...

    @abc.abstractmethod
    async def insert(self, session: AsyncSession, *, entity: TagEntity) -> None: ...

    @abc.abstractmethod
    async def update(self, session: AsyncSession, *, entity: TagEntity) -> None: ...

    @abc.abstractmethod
    async def delete(self, session: AsyncSession, *, identifier: TagIdentifier) -> None: ...

    @abc.abstractmethod
    async def get_item(self, session: AsyncSession, *, identifier: TagIdentifier) -> Optional[TagEntity]: ...

    @abc.abstractmethod
    async def get_list(self, session: AsyncSession, *, tag_identifiers: List[TagIdentifier]) -> List[TagEntity]: ...

    @abc.abstractmethod
    async def batch_delete(self, session: AsyncSession, *, tag_identifiers: List[TagIdentifier]) -> None: ...

    @abc.abstractmethod
    async def rebind_references(
        self, session: AsyncSession, *, from_: List[TagIdentifier], to: TagIdentifier
    ) -> None: ...
