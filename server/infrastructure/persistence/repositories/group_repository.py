from typing import Optional, List

from domain.entities import GroupEntity
from sqlalchemy.ext.asyncio import AsyncSession
from shared.exceptions import PermissionDeniedError
from sqlalchemy import select, update, delete, case, func, insert
from infrastructure.persistence.models import Group, MediaGroupAssociation, Media


class GroupRepository:

    @staticmethod
    async def contains(session: AsyncSession, *, group_id: int) -> bool:
        stmt = select(1).select_from(Group).where(Group.id == group_id)
        exists_result = (await session.execute(stmt)).first() is not None
        return exists_result

    @staticmethod
    async def contains_by_name(session: AsyncSession, *, group_name: str) -> bool:
        stmt = select(1).select_from(Group).where(Group.name == group_name)
        exists_result = (await session.execute(stmt)).first() is not None
        return exists_result

    @staticmethod
    async def get_by_id(session: AsyncSession, *, group_id: int) -> Optional[GroupEntity]:
        result = await session.execute(select(Group).where(Group.id == group_id))
        item: Group = result.scalar_one_or_none()
        if item is None:
            return None
        return item.to_entity()

    @staticmethod
    async def get_by_ids(session: AsyncSession, *, group_ids: List[int]) -> List[GroupEntity]:
        result = await session.execute(select(Group).where(Group.id.in_(group_ids)).order_by(Group.position))
        items: List[Group] = result.scalars().all()
        return [item.to_entity() for item in items]

    @staticmethod
    async def insert(session: AsyncSession, *, entity: GroupEntity) -> GroupEntity:
        group = Group.from_entity(entity)
        session.add(group)
        await session.flush()
        return group.to_entity()

    @staticmethod
    async def update(session: AsyncSession, *, group: GroupEntity) -> None:
        await session.merge(Group.from_entity(group))

    @staticmethod
    async def delete(session: AsyncSession, *, group_id: int) -> None:
        await session.execute(delete(Group).where(Group.id == group_id))

    @staticmethod
    async def clear_inner_all_media_list(session: AsyncSession, *, group_id: int) -> None:
        await session.execute(delete(MediaGroupAssociation).where(MediaGroupAssociation.group_id == group_id))

    @staticmethod
    async def get_by_group_and_media_ids(
        session: AsyncSession, group_id: int, media_ids: list[int]
    ) -> list[MediaGroupAssociation]:
        result = await session.execute(
            select(MediaGroupAssociation)
            .where(
                MediaGroupAssociation.group_id == group_id,
                MediaGroupAssociation.media_id.in_(media_ids),
            )
            .order_by(MediaGroupAssociation.position)
        )
        return result.scalars().all()

    @staticmethod
    async def bulk_update_inner_media_positions(
        session: AsyncSession, group_id: int, media_position_map: dict[int, int]
    ) -> None:
        case_stmt = case(*media_position_map.items(), value=MediaGroupAssociation.media_id)
        await session.execute(
            update(MediaGroupAssociation)
            .where(
                MediaGroupAssociation.group_id == group_id,
                MediaGroupAssociation.media_id.in_(list(media_position_map.keys())),
            )
            .values(position=case_stmt)
        )

    @staticmethod
    async def bulk_update_positions(session: AsyncSession, *, id_position_map: dict[int, int]) -> None:
        if not id_position_map:
            return

        case_stmt = case(*id_position_map.items(), value=Group.id, else_=Group.position)

        await session.execute(
            update(Group).where(Group.id.in_(list(id_position_map.keys()))).values(position=case_stmt)
        )

    # 返回无效的 id 列表
    @staticmethod
    async def find_media_ids_not_in_group(session: AsyncSession, *, group_id: int, media_ids: List[int]) -> List[int]:
        if not media_ids:
            return []
        result = await session.execute(
            select(MediaGroupAssociation.media_id).where(
                MediaGroupAssociation.group_id == group_id,
                MediaGroupAssociation.media_id.in_(media_ids),
            )
        )
        matched_ids = set(row[0] for row in result.fetchall())
        # 差集：找出不在该 group 中的 media_id
        return list(set(media_ids) - matched_ids)

    # 返回无效的 id 列表
    @staticmethod
    async def find_invalid_group_ids(session: AsyncSession, *, group_ids: List[int]) -> List[int]:
        if not group_ids:
            return []
        result = await session.execute(select(Group.id).where(Group.id.in_(group_ids)))
        existing_ids = set(row[0] for row in result.fetchall())
        return list(set(group_ids) - existing_ids)

    @staticmethod
    async def reorder_medias(session: AsyncSession, *, group_id: int, reorder_media_ids: List[int]) -> None:
        # 查询原来的 position
        result = await session.execute(
            select(MediaGroupAssociation.media_id, MediaGroupAssociation.position)
            .where(
                MediaGroupAssociation.group_id == group_id,
                MediaGroupAssociation.media_id.in_(reorder_media_ids),
            )
            .order_by(MediaGroupAssociation.position)
        )
        original = result.all()
        if len(original) != len(reorder_media_ids):
            raise PermissionDeniedError(
                "非法操作：无效的 media_id ", details={"group-id": group_id, "media-id": reorder_media_ids}
            )

        # 提取原 position 区间（例如原来是 [101, 102, 103]）
        original_positions = [row.position for row in original]
        new_mapping = {media_id: pos for media_id, pos in zip(reorder_media_ids, original_positions)}

        # 构建 CASE 表达式
        media_id_case = case(
            {media_id: new_pos for media_id, new_pos in new_mapping.items()}, value=MediaGroupAssociation.media_id
        )

        # 执行 UPDATE
        await session.execute(
            update(MediaGroupAssociation)
            .where(
                MediaGroupAssociation.group_id == group_id, MediaGroupAssociation.media_id.in_(list(new_mapping.keys()))
            )
            .values(position=media_id_case)
        )

    @staticmethod
    async def get_medias_not_in_group(session: AsyncSession, *, group_id: int, media_ids: List[int]) -> List[int]:
        result = await session.execute(
            select(Media.id).where(
                Media.id.in_(media_ids),
                ~Media.id.in_(select(MediaGroupAssociation.media_id).where(MediaGroupAssociation.group_id == group_id)),
            )
        )
        return [row[0] for row in result.fetchall()]

    @staticmethod
    async def bulk_add_medias(session: AsyncSession, *, group_id: int, media_ids: list[int]) -> None:
        if not media_ids:
            return
        result = await session.execute(
            select(func.max(MediaGroupAssociation.position)).where(MediaGroupAssociation.group_id == group_id)
        )
        max_pos = result.scalar() or 0

        inserts = [
            {"group_id": group_id, "media_id": mid, "position": max_pos + i + 1} for i, mid in enumerate(media_ids)
        ]

        await session.execute(insert(MediaGroupAssociation).values(inserts))

    @staticmethod
    async def bulk_remove_medias(session: AsyncSession, *, group_id: int, media_ids: list[int]) -> None:
        await session.execute(
            delete(MediaGroupAssociation).where(
                MediaGroupAssociation.group_id == group_id,
                MediaGroupAssociation.media_id.in_(media_ids),
            )
        )
