from typing import Optional, List

from domain.entities import TagEntity
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete, or_
from domain.value_objects.tag_identifier import TagIdentifier
from infrastructure.persistence.models import Tag, MediaTagAssociation


class TagRepository:

    @staticmethod
    async def get_item(session: AsyncSession, *, identifier: TagIdentifier) -> Optional[TagEntity]:
        stmt = select(Tag)

        if identifier.has_id():
            stmt = stmt.where(Tag.id == identifier.id)
        elif identifier.has_name():
            stmt = stmt.where(Tag.name == identifier.name)
        else:
            raise NotImplemented

        result = await session.execute(stmt)
        db_tag: Optional[Tag] = result.scalar_one_or_none()
        return db_tag.to_entity() if db_tag is not None else None

    @staticmethod
    async def get_list(session: AsyncSession, *, tag_identifiers: List[TagIdentifier]) -> List[TagEntity]:
        tag_ids = {item.id for item in tag_identifiers if item.id}
        tag_names = {item.name for item in tag_identifiers if item.name}

        conditions = []
        if tag_ids:
            conditions.append(Tag.id.in_(tag_ids))
        if tag_names:
            conditions.append(Tag.name.in_(tag_names))

        if not conditions:
            return []

        stmt = select(Tag).where(or_(*conditions))

        result = await session.execute(stmt)
        items: List[Tag] = result.scalars().all()
        return [item.to_entity() for item in items]

    @staticmethod
    async def insert(session: AsyncSession, *, entity: TagEntity) -> TagEntity:
        tag = Tag.from_entity(entity)
        session.add(tag)
        await session.flush()
        return tag.to_entity()

    @staticmethod
    async def update(session: AsyncSession, *, tag: TagEntity) -> None:
        await session.merge(Tag.from_entity(tag))

    @staticmethod
    async def exists(session: AsyncSession, *, identifier: TagIdentifier) -> bool:
        stmt = select(Tag)

        if identifier.has_id():
            stmt = stmt.where(Tag.id == identifier.id)
        elif identifier.name:
            stmt = stmt.where(Tag.name == identifier.name)
        else:
            raise NotImplemented

        entity = await session.execute(stmt)
        return entity.scalar() is not None

    @staticmethod
    async def delete(session: AsyncSession, *, identifier: TagIdentifier) -> None:
        stmt = delete(Tag)
        if identifier.has_id():
            stmt = stmt.where(Tag.id == identifier.id)
        elif identifier.name:
            stmt = stmt.where(Tag.name == identifier.name)
        else:
            raise NotImplemented
        await session.execute(stmt)

    @staticmethod
    async def batch_delete(session: AsyncSession, *, tag_ids: List[int]) -> None:
        await session.execute(delete(Tag).where(Tag.id.in_(tag_ids)))

    @staticmethod
    async def rebind_references(session: AsyncSession, from_tag_id: List[int], to_tag_id: int) -> None:
        await session.execute(
            update(MediaTagAssociation).where(MediaTagAssociation.tag_id.in_(from_tag_id)).values(tag_id=to_tag_id)
        )

    @staticmethod
    async def bulk_remove_medias(session: AsyncSession, *, tag_id: int, media_ids: list[int]) -> None:
        await session.execute(
            delete(MediaTagAssociation).where(
                MediaTagAssociation.tag_id == tag_id, MediaTagAssociation.media_id.in_(media_ids)
            )
        )
