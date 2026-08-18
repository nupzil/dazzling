from abc import ABC, abstractmethod
from typing import Optional, List

from domain.entities import TagEntity
from sqlalchemy.ext.asyncio import AsyncSession


class ITagRepository(ABC):

    @abstractmethod
    async def get(self, session: AsyncSession, *, tag_id: int) -> Optional[TagEntity]: ...

    @abstractmethod
    async def get_many(self, session: AsyncSession, *, tag_ids: List[int]) -> List[TagEntity]: ...

    @abstractmethod
    async def insert(self, session: AsyncSession, *, entity: TagEntity) -> TagEntity: ...

    @abstractmethod
    async def save(self, session: AsyncSession, *, tag: TagEntity) -> None: ...

    @abstractmethod
    async def exists(self, session: AsyncSession, *, tag_id: int) -> bool: ...

    @abstractmethod
    async def exists_by_name(self, session: AsyncSession, *, tag_name: str) -> bool: ...

    @abstractmethod
    async def delete(self, session: AsyncSession, *, tag_id: int) -> None: ...

    @abstractmethod
    async def delete_many(self, session: AsyncSession, *, tag_ids: List[int]) -> None: ...

    @abstractmethod
    async def merge_associations(self, session: AsyncSession, *, from_tag_ids: list[int], to_tag_id: int): ...
