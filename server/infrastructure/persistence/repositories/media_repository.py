from typing import Tuple, List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import delete, select, or_, and_, update, func
from sqlalchemy.dialects.postgresql import insert

from domain.entities import MediaEntity
from domain.value_objects.media_identifier import MediaIdentifier
from infrastructure.persistence.models import (
    Media,
    Image,
    Video,
    ImageFeature,
    Tag,
    VideoFeature,
    VideoFrameFeature,
    MediaTagAssociation,
    Group,
    MediaGroupAssociation,
)


class MediaRepository:

    @staticmethod
    async def contains(session: AsyncSession, *, identifier: MediaIdentifier) -> bool:
        stmt = select(1).select_from(Media)
        if identifier.id:
            stmt.where(Media.id == identifier.id)
        elif identifier.sha1:
            stmt = (
                stmt.join(Media.image)
                .join(Media.video)
                .where(or_(Image.sha1 == identifier.sha1, Video.sha1 == identifier.sha1))
            )
        else:
            raise NotImplementedError
        result = await session.execute(stmt)
        return result.first() is not None

    @staticmethod
    async def get_by_id(session: AsyncSession, *, media_id: int) -> Optional[MediaEntity]:
        result = await session.execute(select(Media).where(Media.id == media_id))
        item: Media = result.scalar_one_or_none()
        if item is None:
            return None
        return item.to_entity()

    @staticmethod
    async def get_by_ids(session: AsyncSession, *, media_ids: List[int]) -> List[MediaEntity]:
        result = await session.execute(select(Media).where(Media.id.in_(media_ids)))
        return [media.to_entity() for media in result.scalars().all()]

    @staticmethod
    async def get_favorite_medias_by_ids(session: AsyncSession, *, media_ids: List[int]) -> List[MediaEntity]:
        result = await session.execute(select(Media).where(Media.id.in_(media_ids)).where(Media.is_favorite == True))
        return [media.to_entity() for media in result.scalars().all()]

    @staticmethod
    async def get_trash_medias_by_ids(session: AsyncSession, *, media_ids: List[int]) -> List[MediaEntity]:
        result = await session.execute(select(Media).where(Media.id.in_(media_ids)).where(Media.is_trashed == True))
        return [media.to_entity() for media in result.scalars().all()]

    @staticmethod
    async def get_trash_medias(session: AsyncSession) -> List[MediaEntity]:
        result = await session.execute(select(Media).where(Media.is_trashed == True))
        return [media.to_entity() for media in result.scalars().all()]

    @staticmethod
    async def get_deleted_media_list(session: AsyncSession) -> List[MediaEntity]:
        result = await session.execute(
            select(Media).join(Media.video).join(Media.image).where(Media.deleted_at.isnot(None))
        )
        return [media.to_entity() for media in result.scalars().all()]

    @staticmethod
    async def insert_image_media(session: AsyncSession, *, media: Media, image: Image, image_feature: ImageFeature):
        session.add(image)
        session.add(media)
        session.add(image_feature)

    @staticmethod
    async def insert_video_media(session: AsyncSession, args: Tuple[Media, Video, VideoFeature, VideoFrameFeature]):
        media, video, video_feature, video_frame_feature = args
        session.add(video)
        session.add(media)
        session.add(video_feature)
        session.add(video_frame_feature)

    @staticmethod
    async def update(session: AsyncSession, *, media: MediaEntity) -> None:
        await session.merge(Media.from_entity(media))

    @staticmethod
    async def delete(session: AsyncSession, *, media_list: List[MediaEntity]) -> None:
        ids = [item.id for item in media_list]
        content_ids = [item.content_id for item in media_list]
        if not ids:
            return
        # 其他的关联数据应该会自动删除
        await session.execute(delete(Media).where(Media.id.in_(ids)))
        await session.execute(delete(Image).where(Image.id.in_(content_ids)))
        await session.execute(delete(Video).where(Video.id.in_(content_ids)))

    @staticmethod
    async def bulk_mark_deleted(session: AsyncSession, *, media_list: List[MediaEntity]) -> None:
        if not media_list:
            return
        do_ids = [item.id for item in media_list]
        await session.execute(
            update(Media).where(Media.id.in_(do_ids), Media.deleted_at == None).values(deleted_at=func.now())
        )

    @classmethod
    async def clean_trash(cls, session: AsyncSession) -> None:
        rows = await session.execute(select(Media).where(Media.is_trashed == True))
        medias: List[Media] = rows.scalars().all()

        await cls.bulk_mark_deleted(session=session, media_list=medias)

    @classmethod
    async def delete_trash_items(cls, session: AsyncSession, *, media_ids: List[int]) -> None:
        rows = await session.execute(select(Media).where(Media.is_trashed == True, Media.id.in_(media_ids)))
        medias: List[Media] = rows.scalars().all()
        await cls.bulk_mark_deleted(session=session, media_list=medias)

    @staticmethod
    async def get_tag_ids_for_media(session: AsyncSession, *, media_id: int) -> List[int]:
        result = await session.execute(
            select(Tag.id).join(
                MediaTagAssociation,
                and_(MediaTagAssociation.tag_id == Tag.id, MediaTagAssociation.media_id == media_id),
            )
        )
        return result.scalars().all()

    @staticmethod
    async def add_tags_to_media(session: AsyncSession, *, media_id: int, tags: List[int]) -> None:
        data = [MediaTagAssociation.create(tag_id=tag_id, media_id=media_id) for tag_id in tags]
        session.add_all(data)

    @staticmethod
    async def bulk_add_tags(session: AsyncSession, *, media_ids: List[int], tag_ids: List[int]) -> None:
        stmt = (
            insert(MediaTagAssociation)
            .values([{"media_id": media_id, "tag_id": tag_id} for media_id in media_ids for tag_id in tag_ids])
            .on_conflict_do_nothing(index_elements=["media_id", "tag_id"])
        )
        await session.execute(stmt)

    @staticmethod
    async def bulk_add_groups(session: AsyncSession, *, media_ids: List[int], group_ids: List[int]) -> None:
        stmt = (
            insert(MediaGroupAssociation)
            .values([{"media_id": media_id, "group_id": group_id} for media_id in media_ids for group_id in group_ids])
            .on_conflict_do_nothing(index_elements=["media_id", "group_id"])
        )
        await session.execute(stmt)

    @staticmethod
    async def remove_tags_from_media(session: AsyncSession, *, media_id: int, tags: List[int]) -> None:
        await session.execute(
            delete(MediaTagAssociation)
            .where(MediaTagAssociation.media_id == media_id)
            .where(MediaTagAssociation.tag_id.in_(tags))
        )

    @staticmethod
    async def bulk_trash(session: AsyncSession, *, media_list: List[MediaEntity]) -> None:
        if not media_list:
            return
        do_ids = [item.id for item in media_list]
        await session.execute(
            update(Media)
            .where(Media.id.in_(do_ids), Media.is_trashed == False)
            .values(is_trashed=True, trashed_at=func.now())
        )

    @staticmethod
    async def bulk_restore(session: AsyncSession, *, media_list: List[MediaEntity]) -> None:
        if not media_list:
            return
        do_ids = [item.id for item in media_list]
        await session.execute(
            update(Media)
            .where(Media.id.in_(do_ids), Media.is_trashed == True)
            .values(is_trashed=False, trashed_at=None)
        )

    @staticmethod
    async def bulk_favorite(session: AsyncSession, *, media_list: List[MediaEntity]) -> None:
        if not media_list:
            return
        do_ids = [item.id for item in media_list]
        await session.execute(
            update(Media)
            .where(Media.id.in_(do_ids), Media.is_favorite == False)
            .values(is_favorite=True, favorite_at=func.now())
        )

    @staticmethod
    async def bulk_unfavorite(session: AsyncSession, *, media_list: List[MediaEntity]) -> None:
        if not media_list:
            return
        do_ids = [item.id for item in media_list]
        await session.execute(
            update(Media)
            .where(Media.id.in_(do_ids), Media.is_favorite == True)
            .values(is_favorite=False, favorite_at=None)
        )

    @staticmethod
    async def get_group_ids_for_media(session: AsyncSession, *, media_id: int) -> List[int]:
        result = await session.execute(
            select(Group.id).join(
                MediaGroupAssociation,
                and_(MediaGroupAssociation.group_id == Group.id, MediaGroupAssociation.media_id == media_id),
            )
        )
        return result.scalars().all()

    @staticmethod
    async def add_groups_to_media(session: AsyncSession, *, media_id: int, groups: List[int]) -> None:
        # todo 分组内媒体的排序
        data = [MediaGroupAssociation.create(group_id=group_id, media_id=media_id, position=0) for group_id in groups]
        session.add_all(data)
        await session.flush()

    @staticmethod
    async def remove_groups_from_media(session: AsyncSession, *, media_id: int, groups: List[int]) -> None:
        await session.execute(
            delete(MediaGroupAssociation)
            .where(MediaGroupAssociation.media_id == media_id)
            .where(MediaGroupAssociation.group_id.in_(groups))
        )

    @staticmethod
    async def move_media_between_tags(
        session: AsyncSession,
        *,
        from_tag_id: int,
        to_tag_ids: List[int],
        media_ids: List[int],
    ) -> None:
        await session.execute(
            delete(MediaTagAssociation).where(
                MediaTagAssociation.media_id.in_(media_ids), MediaTagAssociation.tag_id == from_tag_id
            )
        )
        await MediaRepository.bulk_add_tags(session, media_ids=media_ids, tag_ids=to_tag_ids)

    @staticmethod
    async def move_media_between_groups(
        session: AsyncSession,
        *,
        from_group_id: int,
        to_group_ids: List[int],
        media_ids: List[int],
    ) -> None:
        await session.execute(
            delete(MediaGroupAssociation).where(
                MediaGroupAssociation.media_id.in_(media_ids), MediaGroupAssociation.group_id == from_group_id
            )
        )
        await MediaRepository.bulk_add_groups(session, media_ids=media_ids, group_ids=to_group_ids)
