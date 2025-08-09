from dataclasses import dataclass

from domain.services import FavoriteService
from core import register_command_handler, HandlerProtocol
from application.contracts.commands import AddMediaToFavoriteCommand, RemoveMediaFromFavoriteCommand
from infrastructure.persistence.unit_of_work import UnitOfWorkFactory


@register_command_handler(AddMediaToFavoriteCommand)
@dataclass
class AddToFavoriteCommandHandler(HandlerProtocol):
    favorite_service: FavoriteService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: AddMediaToFavoriteCommand) -> None:
        async with self.unit_of_work_factory.create() as uow:
            await self.favorite_service.add_to_favorite(session=uow.session, command=command)


@register_command_handler(RemoveMediaFromFavoriteCommand)
@dataclass
class RemoveFromFavoriteCommandHandler(HandlerProtocol):
    favorite_service: FavoriteService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: RemoveMediaFromFavoriteCommand) -> None:
        async with self.unit_of_work_factory.create() as uow:
            await self.favorite_service.remove_from_favorite(session=uow.session, command=command)
