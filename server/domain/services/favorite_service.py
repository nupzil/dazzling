from typing import List
from sqlalchemy.ext.asyncio import AsyncSession

from domain.entities import MediaEntity
from application.contracts.commands import AddMediaToFavoriteCommand, RemoveMediaFromFavoriteCommand
from infrastructure.persistence.repositories import MediaRepository


class FavoriteService:
    async def add_to_favorite(self, session: AsyncSession, *, command: AddMediaToFavoriteCommand) -> None:
        items: List[MediaEntity] = await MediaRepository.get_by_ids(session, media_ids=command.media_ids)
        for item in items:  # type: MediaEntity
            item.mark_as_favorite()
        await MediaRepository.bulk_favorite(session, media_list=items)

    async def remove_from_favorite(self, session: AsyncSession, *, command: RemoveMediaFromFavoriteCommand) -> None:
        items: List[MediaEntity] = await MediaRepository.get_favorite_medias_by_ids(
            session, media_ids=command.media_ids
        )
        for item in items:  # type: MediaEntity
            item.unmark_as_favorite()
        await MediaRepository.bulk_unfavorite(session, media_list=items)
