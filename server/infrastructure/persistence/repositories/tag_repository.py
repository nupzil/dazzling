from typing import Optional, List

from domain.entities import TagEntity
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, update, func

from domain.repositories.tag_repo import ITagRepository
from infrastructure.persistence.models import Tag, MediaTagAssociation


class TagRepository(ITagRepository):

    async def get(self, session: AsyncSession, *, tag_id: int) -> Optional[TagEntity]:
        stmt = select(Tag).where(Tag.id == tag_id)
        result = await session.execute(stmt)
        db_tag: Optional[Tag] = result.scalar_one_or_none()
        return db_tag.to_entity() if db_tag is not None else None

    async def get_many(self, session: AsyncSession, *, tag_ids: List[int]) -> List[TagEntity]:
        stmt = select(Tag).where(Tag.id.in_(tag_ids))
        result = await session.execute(stmt)
        items: List[Tag] = list(result.scalars().all())
        return [item.to_entity() for item in items]

    async def exists(self, session: AsyncSession, *, tag_id: int) -> bool:
        stmt = select(1).select_from(Tag).where(Tag.id == tag_id).limit(1)
        result = await session.execute(stmt)
        return result.first() is not None

    async def exists_by_name(self, session: AsyncSession, *, tag_name: str) -> bool:
        stmt = select(1).select_from(Tag).where(Tag.name == tag_name).limit(1)
        result = await session.execute(stmt)
        return result.first() is not None

    async def insert(self, session: AsyncSession, *, entity: TagEntity) -> TagEntity:
        tag = Tag.from_entity(entity)
        session.add(tag)
        await session.flush()
        entity.id = tag.id
        entity.created_at = tag.created_at
        entity.mark_persisted()
        return entity

    async def save(self, session: AsyncSession, *, tag: TagEntity) -> None:
        if not tag.is_dirty:
            return
        stmt = update(Tag).where(Tag.id == tag.id).values(name=tag.name)
        await session.execute(stmt)
        tag.mark_persisted()

    async def delete(self, session: AsyncSession, *, tag_id: int) -> None:
        await session.execute(delete(Tag).where(Tag.id == tag_id))

    async def delete_many(self, session: AsyncSession, *, tag_ids: List[int]) -> None:
        await session.execute(delete(Tag).where(Tag.id.in_(tag_ids)))

    async def merge_associations(self, session: AsyncSession, *, from_tag_ids: list[int], to_tag_id: int):
        # 标签是没有排序等关系的直接迁移就行了.
        conflict_subquery = (
            select(MediaTagAssociation.media_id)
            .where(MediaTagAssociation.tag_id == to_tag_id)
        )
        # 先删除需要迁移的标签中已存在于目标标签内的媒体的关联关系
        delete_stmt = (
            delete(MediaTagAssociation)
            .where(MediaTagAssociation.tag_id.in_(from_tag_ids))
            .where(MediaTagAssociation.media_id.in_(conflict_subquery))
        )
        await session.execute(delete_stmt)

        # 直接更新关系
        update_stmt = (
            update(MediaTagAssociation)
            .where(MediaTagAssociation.tag_id.in_(from_tag_ids))
            .values(tag_id=to_tag_id, created_at=func.now())
        )
        await session.execute(update_stmt)
