from typing import List

from sqlalchemy.ext.asyncio import AsyncSession

from application.contracts.commands.media import DeleteTrashItemsCommand
from domain.entities import MediaEntity
from infrastructure.persistence.repositories import MediaRepository
from application.contracts.commands import MoveToTrashCommand, RestoreTrashItemsCommand


class TrashService:
    async def move_to_trash(self, session: AsyncSession, *, command: MoveToTrashCommand) -> None:
        items: List[MediaEntity] = await MediaRepository.get_by_ids(session, media_ids=command.media_ids)
        for item in items:  # type: MediaEntity
            item.move_to_trash()
        # todo 没有批量更新，现在只能两边一起写逻辑了
        await MediaRepository.bulk_trash(session, media_list=items)

    async def restore_trash_items(self, session: AsyncSession, *, command: RestoreTrashItemsCommand) -> None:
        items: List[MediaEntity] = await MediaRepository.get_trash_medias_by_ids(session, media_ids=command.media_ids)
        for item in items:  # type: MediaEntity
            item.restore_from_trash()
        # todo 没有批量更新，现在只能两边一起写逻辑了
        await MediaRepository.bulk_restore(session, media_list=items)

    async def restore_from_trash(self, session: AsyncSession) -> None:
        items: List[MediaEntity] = await MediaRepository.get_trash_medias(session)
        for item in items:  # type: MediaEntity
            item.restore_from_trash()
        # todo 没有批量更新，现在只能两边一起写逻辑了
        await MediaRepository.bulk_restore(session, media_list=items)

    async def clean_trash(self, session: AsyncSession) -> None:
        await MediaRepository.clean_trash(session)

    async def delete_trash_items(self, session: AsyncSession, *, command: DeleteTrashItemsCommand) -> None:
        await MediaRepository.delete_trash_items(session, media_ids=command.media_ids)
