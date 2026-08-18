from typing import Optional
from sqlalchemy import delete, select, or_, update, func, and_
from sqlalchemy.dialects.postgresql import insert

from domain.entities import MediaEntity
from domain.repositories.media_repo import IMediaRepository
from infrastructure.persistence.models import (
    Media,
    Image,
    Video,
    ImageFeature,
    VideoFeature,
    VideoFrameFeature,
    MediaTagAssociation,
    MediaGroupAssociation,
)
from shared.enums import MediaType


class MediaRepository(IMediaRepository):

    async def exists(self, session, *, media_id: int) -> bool:
        stmt = (
            select(1)
            .select_from(Media)
            .where(Media.id == media_id)
        )
        result = await session.execute(stmt)
        return result.first() is not None

    async def exists_by_sha1(self, session, *, sha1: str) -> bool:
        stmt = (
            select(1)
            .select_from(Media)
            .join(Media.image)
            .join(Media.video)
            .where(or_(Image.sha1 == sha1, Video.sha1 == sha1))
        )
        result = await session.execute(stmt)
        return result.first() is not None

    async def get(self, session, *, media_id: int) -> Optional[MediaEntity]:
        result = await session.execute(select(Media).where(Media.id == media_id))
        item: Media = result.scalar_one_or_none()
        if item is None:
            return None
        return item.to_entity()

    async def get_many(self, session, *, media_ids: list[int]) -> list[MediaEntity]:
        stmt = (
            select(Media)
            .where(Media.id.in_(media_ids))
        )
        result = await session.execute(stmt)
        return [media.to_entity() for media in result.scalars().all()]

    async def save(self, session, *, media: MediaEntity) -> None:
        if not media.is_dirty:
            return

        stmt = (
            update(Media)
            .where(Media.id == media.id)
            .values(**media.get_dirty_fields())
        )

        await session.execute(stmt)
        media.mark_persisted()

    async def delete(self, session, *, media_ids: list[int]) -> None:
        if not media_ids:
            return
        # --- 1. 准备数据：通过 media_ids 找到所有的 content_ids 和类型 ---
        # 先把需要删除的对应关系查出来，避免后续多次扫描 Media 表
        stmt = select(Media.content_id, Media.media_type).where(Media.id.in_(media_ids))
        result = await session.execute(stmt)
        rows = result.all()

        image_content_ids = [r.content_id for r in rows if r.media_type == MediaType.IMAGE]
        video_content_ids = [r.content_id for r in rows if r.media_type == MediaType.VIDEO]

        # --- 2. 删除最底层的 Feature 数据 ---
        # 删除 ImageFeature
        if image_content_ids:
            await session.execute(
                delete(ImageFeature).where(ImageFeature.image_id.in_(image_content_ids))
            )

        # 删除 Video 相关 Feature
        if video_content_ids:
            await session.execute(
                delete(VideoFeature).where(VideoFeature.video_id.in_(video_content_ids))
            )
            await session.execute(
                delete(VideoFrameFeature).where(VideoFrameFeature.video_id.in_(video_content_ids))
            )

        # --- 3. 删除 Content 数据 (Image/Video) ---
        if image_content_ids:
            await session.execute(delete(Image).where(Image.id.in_(image_content_ids)))
        if video_content_ids:
            await session.execute(delete(Video).where(Video.id.in_(video_content_ids)))

        # --- 4. 删除中间表关联 (Tag/Group) ---
        await session.execute(
            delete(MediaTagAssociation).where(MediaTagAssociation.media_id.in_(media_ids))
        )
        await session.execute(
            delete(MediaGroupAssociation).where(MediaGroupAssociation.media_id.in_(media_ids))
        )

        final_stmt = delete(Media).where(Media.id.in_(media_ids))
        res = await session.execute(final_stmt, execution_options={"synchronize_session": False})
        return res.rowcount

    # ------------------------ 状态 ------------------------

    async def is_modifiable(self, session, *, media_id: int) -> bool:
        stmt = (
            select(1)
            .select_from(Media)
            .where(Media.id == media_id)
            .where(Media.is_trashed.is_(False))
            .where(Media.deleted_at.is_(None))
        )
        result = await session.execute(stmt)
        return result.first() is not None

    async def get_unmodifiable_ids(self, session, *, media_ids: list[int]) -> set[int]:
        if not media_ids:
            return set()
        stmt = (
            select(Media.id)
            .where(Media.id.in_(media_ids))
            .where(or_(Media.is_trashed.is_(True), Media.deleted_at.isnot(None)))
        )
        result = await session.execute(stmt)
        return set(result.scalars().all())

    async def get_all_trashed_media(self, session) -> list[int]:
        stmt = (
            select(Media.id)
            .where(and_(Media.is_trashed.is_(True), Media.deleted_at.is_(None)))
        )
        result = await session.execute(stmt)
        return list(result.scalars().all())

    # 移入回收站
    async def trash(self, session, *, media_ids: list[int]) -> None:
        stmt = (
            update(Media)
            # 因为有修改时间, 所以需要加上这个判断
            .where(Media.is_trashed.is_(False))
            .where(Media.id.in_(media_ids))
            .values(trashed_at=func.now(), is_trashed=True)
        )
        await session.execute(stmt)

    # 从回收站恢复
    # 如果 media_ids 为 None，则恢复当前用户回收站内的所有文件。
    async def restore(self, session, *, media_ids: Optional[list[int]] = None) -> int:
        stmt = (
            update(Media)
            .where(Media.is_trashed.is_(True))
            .where(Media.deleted_at.is_(None))  # 只能恢复尚未标记删除的内容
            .values(is_trashed=False, trashed_at=None)
        )

        if media_ids is not None:
            if not media_ids:
                return 0
            stmt = stmt.where(Media.id.in_(media_ids))

        result = await session.execute(stmt)
        return result.rowcount

    async def clean_trash(self, session) -> None:
        stmt = (
            update(Media)
            .where(Media.is_trashed.is_(True))
            .where(Media.deleted_at.is_(None))
            .values(deleted_at=func.now(), is_trashed=False)  # 此处不修改状态应该也没问题
        )
        await session.execute(stmt)

    async def favorite(self, session, *, media_ids: list[int]) -> None:
        if not media_ids:
            return
        stmt = (
            update(Media)
            .where(Media.id.in_(media_ids))
            .where(Media.is_favorite.is_(False))
            .values(is_favorite=True, favorite_at=func.now())
        )
        await session.execute(stmt)

    async def unfavorite(self, session, *, media_ids: list[int]) -> None:
        if not media_ids:
            return
        stmt = (
            update(Media)
            .where(Media.id.in_(media_ids))
            .where(Media.is_favorite.is_(True))
            .values(is_favorite=False, favorite_at=None)
        )
        await session.execute(stmt)

    # 标记删除 - 任何媒体都可以不限定是回收站内的
    async def mark_deleted(self, session, *, media_ids: list[int]) -> None:
        if not media_ids:
            return
        stmt = (
            update(Media)
            .where(Media.id.in_(media_ids))
            .where(Media.deleted_at.is_(None))
            .values(deleted_at=func.now())
        )
        await session.execute(stmt)

    # ------------------------ 关系 ------------------------

    async def get_tag_ids(self, session, *, media_id: int) -> list[int]:
        stmt = (
            select(MediaTagAssociation.tag_id)
            .where(MediaGroupAssociation.media_id == media_id)
        )
        result = await session.execute(stmt)
        return list(result.scalars().all())

    async def get_group_ids(self, session, *, media_id: int) -> list[int]:
        stmt = (
            select(MediaGroupAssociation.group_id)
            .where(MediaGroupAssociation.media_id == media_id)
        )
        result = await session.execute(stmt)
        return list(result.scalars().all())

    async def attach_tags(self, session, *, media_ids: list[int], tag_ids: list[int]) -> None:
        stmt = (
            insert(MediaTagAssociation)
            .values([{"media_id": media_id, "tag_id": tag_id} for media_id in media_ids for tag_id in tag_ids])
            .on_conflict_do_nothing(index_elements=["media_id", "tag_id"])
        )
        await session.execute(stmt)

    async def detach_tags(self, session, *, media_ids: list[int], tag_ids: list[int]) -> None:
        stmt = (
            delete(MediaTagAssociation)
            .where(MediaTagAssociation.tag_id.in_(tag_ids))
            .where(MediaTagAssociation.media_id.in_(media_ids))
        )
        await session.execute(stmt)

    async def clear_tags(self, session, *, media_ids: list[int]) -> None:
        stmt = (
            delete(MediaTagAssociation)
            .where(MediaTagAssociation.media_id.in_(media_ids))
        )
        await session.execute(stmt)
