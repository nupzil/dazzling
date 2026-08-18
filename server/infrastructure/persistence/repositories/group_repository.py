from collections import defaultdict
from typing import Optional, List

from domain.entities import GroupEntity
from sqlalchemy.ext.asyncio import AsyncSession

from domain.repositories.group_repo import IGroupRepository
from sqlalchemy import select, update, delete, case, func, bindparam
from sqlalchemy.dialects.postgresql import insert

from domain.value_objects import GroupMember
from infrastructure.persistence.models import Group, MediaGroupAssociation, Media


class GroupRepository(IGroupRepository):
    async def get(self, session: AsyncSession, *, group_id: int) -> Optional[GroupEntity]:
        result = await session.execute(select(Group).where(Group.id == group_id))
        item: Group = result.scalar_one_or_none()
        if item is None:
            return None
        return item.to_entity()

    async def get_many(self, session: AsyncSession, *, group_ids: List[int]) -> List[GroupEntity]:
        result = await session.execute(select(Group).where(Group.id.in_(group_ids)).order_by(Group.position))
        items: List[Group] = result.scalars().all()
        return [item.to_entity() for item in items]

    async def get_all_ids(self, session) -> list[int]:
        stmt = select(Group.id).select_from(Group).order_by(Group.position)
        result = await session.execute(stmt)
        return list(result.all())

    async def get_max_position(self, session) -> int:
        stmt = select(func.coalesce(func.max(Group.position), 0))
        result = await session.execute(stmt)
        return result.scalar()

    async def get_members(self, session, *, group_id: int) -> list[GroupMember]:
        stmt = (
            select(MediaGroupAssociation.media_id, MediaGroupAssociation.position)
            .join(Media, MediaGroupAssociation.media_id == Media.id)
            .where(MediaGroupAssociation.group_id == group_id)
            .where(Media.is_trashed.is_(False))
            .where(Media.deleted_at.is_(None))
            .order_by(MediaGroupAssociation.position.asc())
        )
        result = await session.execute(stmt)
        return [GroupMember(media_id=m, position=p) for m, p in result.all()]

    async def get_group_members_map(self, session, *, group_ids: list[int]) -> dict[int, list[GroupMember]]:
        stmt = (
            select(
                MediaGroupAssociation.group_id,
                MediaGroupAssociation.media_id,
                MediaGroupAssociation.position
            )
            .join(Media, MediaGroupAssociation.media_id == Media.id)
            .where(MediaGroupAssociation.group_id.in_(group_ids))
            .where(Media.is_trashed.is_(False))
            .where(Media.deleted_at.is_(None))
            .order_by(MediaGroupAssociation.group_id.asc(), MediaGroupAssociation.position.asc())
        )
        result = await session.execute(stmt)

        members_map: dict[int, list[GroupMember]] = defaultdict(list)
        for group_id, media_id, position in result.all():
            members_map[group_id].append(GroupMember(media_id=media_id, position=position))

        return dict(members_map)

    async def get_group_members_max_position(self, session, *, group_ids: list[int]) -> dict[int, int]:
        stmt = (
            select(
                MediaGroupAssociation.group_id,
                func.max(MediaGroupAssociation.position)
            )
            .join(Media, MediaGroupAssociation.media_id == Media.id)
            .where(MediaGroupAssociation.group_id.in_(group_ids))
            .where(Media.is_trashed.is_(False))
            .where(Media.deleted_at.is_(None))
            .group_by(MediaGroupAssociation.group_id)
        )
        result = await session.execute(stmt)

        return {group_id: max_pos or 0 for group_id, max_pos in result.all()}

    async def get_group_media_map(self, session, *, media_ids: list[int]) -> list[tuple[int, list[int]]]:
        if not media_ids:
            return []
        stmt = (
            select(
                MediaGroupAssociation.group_id,
                MediaGroupAssociation.media_id,
            )
            .join(Media, Media.id == MediaGroupAssociation.media_id)
            .where(MediaGroupAssociation.media_id.in_(media_ids))
            .where(Media.deleted_at.is_(None))
        )
        result = await session.execute(stmt)
        group_map: dict[int, list[int]] = defaultdict(list)
        for group_id, media_id in result.all():
            group_map[group_id].append(media_id)

        return [(gid, list(mids)) for gid, mids in group_map.items()]

    async def bulk_update_member_positions(self, session, *, update_data: list[dict]):
        if not update_data:
            return
        stmt = (
            update(MediaGroupAssociation)
            .where(
                MediaGroupAssociation.group_id == bindparam("group_id"),
                MediaGroupAssociation.media_id == bindparam("media_id"),
            )
            .values(position=bindparam("position"), created_at=func.now())
        )
        await session.execute(stmt, update_data)

    async def exists(self, session: AsyncSession, *, group_id: int) -> bool:
        stmt = select(1).select_from(Group).where(Group.id == group_id)
        exists_result = (await session.execute(stmt)).first() is not None
        return exists_result

    async def exists_by_name(self, session: AsyncSession, *, group_name: str) -> bool:
        stmt = select(1).select_from(Group).where(Group.name == group_name)
        exists_result = (await session.execute(stmt)).first() is not None
        return exists_result

    async def insert(self, session: AsyncSession, *, entity: GroupEntity) -> GroupEntity:
        group = Group.from_entity(entity)
        session.add(group)
        await session.flush()
        entity.id = group.id
        entity.created_at = group.created_at
        entity.updated_at = group.updated_at
        entity.mark_persisted()
        return entity

    async def save(self, session: AsyncSession, *, group: GroupEntity) -> None:
        if group.is_dirty:
            await session.execute(update(Group).where(Group.id == group.id).values(**group.get_dirty_fields()))

        if group.added_members:
            await self.add_members(session, group_id=group.id, members=group.added_members)

        if group.removed_member_ids:
            await self.remove_members(session, group_id=group.id, member_ids=group.removed_member_ids)

        if group.updated_members:
            updates = {m.media_id: m.position for m in group.updated_members if m not in group.added_members}
            if updates:
                await self.update_member_positions(session, group_id=group.id, position_map=updates)

        if group.should_clear_all_members:
            await self.remove_all_members(session, group_id=group.id)

        group.mark_persisted()

    async def delete(self, session: AsyncSession, *, group_id: int) -> None:
        await session.execute(delete(Group).where(Group.id == group_id))

    async def delete_many(self, session: AsyncSession, *, group_ids: List[int]) -> None:
        await session.execute(delete(Group).where(Group.id.in_(group_ids)))

    async def update_positions(self, session: AsyncSession, *, position_map: dict[int, int]) -> None:
        if not position_map:
            return
        case_stmt = case(*position_map.items(), value=Group.id, else_=Group.position)
        await session.execute(
            update(Group).where(Group.id.in_(list(position_map.keys()))).values(position=case_stmt)
        )

    @classmethod
    async def get_member_ids(cls, session: AsyncSession, *, group_id: int) -> list[int]:
        stmt = (
            select(MediaGroupAssociation.media_id)
            .where(MediaGroupAssociation.group_id == group_id)
            .order_by(MediaGroupAssociation.position.asc())
        )
        result = await session.execute(stmt)
        return list(result.scalars().all())

    @classmethod
    async def add_members(cls, session, *, group_id: int, members: list[GroupMember]) -> None:
        if not members:
            return
        insert_values = []
        for member in members:
            insert_values.append({"group_id": group_id, "media_id": member.media_id, "position": member.position})
        stmt = (
            insert(MediaGroupAssociation)
            .values(insert_values)
            .on_conflict_do_nothing(index_elements=["media_id", "group_id"])
        )
        await session.execute(stmt)

    @classmethod
    async def remove_members(cls, session, *, group_id: int, member_ids: list[int]) -> None:
        stmt = (
            delete(MediaGroupAssociation)
            .where(MediaGroupAssociation.group_id == group_id)
            .where(MediaGroupAssociation.media_id.in_(member_ids))
        )
        await session.execute(stmt)

    @classmethod
    async def remove_all_members(cls, session, *, group_id: int) -> None:
        stmt = (
            delete(MediaGroupAssociation)
            .where(MediaGroupAssociation.group_id == group_id)
        )
        await session.execute(stmt)

    @classmethod
    async def update_member_positions(cls, session, group_id: int, position_map: dict[int, int]) -> None:
        if not position_map:
            return

        target_ids = list(position_map.keys())
        case_stmt = case(*position_map.items(), value=MediaGroupAssociation.media_id)

        await session.execute(
            update(MediaGroupAssociation)
            .where(
                MediaGroupAssociation.group_id == group_id,
                MediaGroupAssociation.media_id.in_(target_ids),
            )
            .values(position=case_stmt)
        )
