from typing import Optional, List

from sqlalchemy.ext.asyncio import AsyncSession

from shared.exceptions import NotFoundError
from domain.entities import MediaEntity
from application.contracts.commands.media import (
    DeleteMediaCommand,
    SetGroupsToMediaCommand,
    AddTagsToMediasCommand,
    AddGroupsToMediasCommand,
    MoveMediaBetweenTagsCommand,
    MoveMediaBetweenGroupsCommand,
)
from domain.value_objects.media_identifier import MediaIdentifier
from infrastructure.persistence.repositories import MediaRepository
from application.contracts.commands import (
    UpdateMediaCommand,
    SetTagsToMediaCommand,
    AddTagsToMediaCommand,
    RemoveTagsFromMediaCommand,
)


class MediaService:

    async def update(self, *, session: AsyncSession, command: UpdateMediaCommand):
        entity: Optional[MediaEntity] = await MediaRepository.get_by_id(session=session, media_id=command.media_id)
        if not entity:
            raise NotFoundError(f"找不到对应的 Media {command.media_id}")

        entity.update_description(description=command.description)
        await MediaRepository.update(session=session, media=entity)

    async def delete(self, *, session: AsyncSession, command: DeleteMediaCommand):
        items: List[MediaEntity] = await MediaRepository.get_by_ids(session=session, media_ids=command.media_ids)
        if not items:
            return
        await MediaRepository.bulk_mark_deleted(session, media_list=items)

    async def set_tags(self, *, session: AsyncSession, command: SetTagsToMediaCommand) -> None:
        media: Optional[MediaEntity] = await MediaRepository.get_by_id(session=session, media_id=command.media_id)
        if not media:
            raise NotFoundError(f"找不到对应的 Media {command.media_id}")

        existing_tag_ids = await MediaRepository.get_tag_ids_for_media(session, media_id=command.media_id)

        to_add, to_remove = media.compute_tag_diff(existing=existing_tag_ids, desired=command.tag_ids)

        if to_add:
            await MediaRepository.add_tags_to_media(session, media_id=command.media_id, tags=to_add)

        if to_remove:
            await MediaRepository.remove_tags_from_media(session, media_id=command.media_id, tags=to_remove)

    async def add_tags(self, *, session: AsyncSession, command: AddTagsToMediaCommand) -> None:
        """
        与数据库比较如果存在多余的标签则新增，否则无视
        todo 支持使用 TagIdentifier 作为标签参数
        1、todo 如果使用的是 TagIdentifier.name 标签不存在就先新增标签再添加
        """
        media: Optional[MediaEntity] = await MediaRepository.get_by_id(session=session, media_id=command.media_id)
        if not media:
            raise NotFoundError(f"找不到对应的 Media {command.media_id}")

        existing_tag_ids = await MediaRepository.get_tag_ids_for_media(session, media_id=command.media_id)

        to_add, _ = media.compute_tag_diff(existing=existing_tag_ids, desired=command.tag_ids)

        if to_add:
            await MediaRepository.add_tags_to_media(session, media_id=command.media_id, tags=list(to_add))

    async def remove_tags(self, *, session: AsyncSession, command: RemoveTagsFromMediaCommand) -> None:
        if not await MediaRepository.contains(session=session, identifier=MediaIdentifier(id=command.media_id)):
            raise NotFoundError(f"找不到对应的 Media {command.media_id}")

        if command.tag_ids:
            await MediaRepository.remove_tags_from_media(session, media_id=command.media_id, tags=command.tag_ids)

    async def set_groups(self, *, session: AsyncSession, command: SetGroupsToMediaCommand) -> None:
        media: Optional[MediaEntity] = await MediaRepository.get_by_id(session=session, media_id=command.media_id)
        if not media:
            raise NotFoundError(f"找不到对应的 Media {command.media_id}")

        existing_tag_ids = await MediaRepository.get_group_ids_for_media(session, media_id=command.media_id)

        to_add, to_remove = media.compute_tag_diff(existing=existing_tag_ids, desired=command.group_ids)

        if to_add:
            await MediaRepository.add_groups_to_media(session, media_id=command.media_id, groups=to_add)

        if to_remove:
            await MediaRepository.remove_groups_from_media(session, media_id=command.media_id, groups=to_remove)

    async def bulk_add_tags(self, *, session: AsyncSession, command: AddTagsToMediasCommand) -> None:
        await MediaRepository.bulk_add_tags(session, media_ids=command.media_ids, tag_ids=command.tag_ids)

    async def bulk_add_groups(self, *, session: AsyncSession, command: AddGroupsToMediasCommand) -> None:
        await MediaRepository.bulk_add_groups(session, media_ids=command.media_ids, group_ids=command.group_ids)

    async def move_media_between_tags(self, *, session: AsyncSession, command: MoveMediaBetweenTagsCommand) -> None:
        await MediaRepository.move_media_between_tags(
            session,
            media_ids=command.media_ids,
            to_tag_ids=command.to_tags,
            from_tag_id=command.from_tag,
        )

    async def move_media_between_groups(self, *, session: AsyncSession, command: MoveMediaBetweenGroupsCommand) -> None:
        await MediaRepository.move_media_between_groups(
            session,
            media_ids=command.media_ids,
            to_group_ids=command.to_groups,
            from_group_id=command.from_group,
        )
