from dataclasses import dataclass

from application.contracts.commands.media import (
    AddMediaToGroupsCommand, SetMediaGroupsCommand, RemoveMediaFromGroupsCommand, MoveMediaBetweenGroupsCommand
)
from core import HandlerProtocol
from domain.services import MediaService
from infrastructure.framework.decorators.decorator import register_command_handler
from infrastructure.persistence.unit_of_work import UnitOfWorkFactory


@register_command_handler(SetMediaGroupsCommand)
@dataclass
class SetMediaGroupsCommandHandler(HandlerProtocol):
    media_service: MediaService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: SetMediaGroupsCommand) -> None:
        async with self.unit_of_work_factory.create() as uow:
            await self.media_service.replace_media_groups(
                uow.session,
                media_id=command.media_id,
                group_ids=command.group_ids,
            )


@register_command_handler(AddMediaToGroupsCommand)
@dataclass
class AddMediaToGroupsCommandHandler(HandlerProtocol):
    media_service: MediaService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: AddMediaToGroupsCommand) -> None:
        if not command.media_ids or not command.group_ids:
            return
        async with self.unit_of_work_factory.create() as uow:
            await self.media_service.add_media_to_groups(
                uow.session,
                media_ids=command.media_ids,
                group_ids=command.group_ids,
            )


@register_command_handler(RemoveMediaFromGroupsCommand)
@dataclass
class RemoveMediaFromGroupsCommandHandler(HandlerProtocol):
    media_service: MediaService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: RemoveMediaFromGroupsCommand) -> None:
        if not command.media_ids or not command.group_ids:
            return
        async with self.unit_of_work_factory.create() as uow:
            await self.media_service.remove_media_from_groups(
                uow.session,
                media_ids=command.media_ids,
                group_ids=command.group_ids,
            )


@register_command_handler(MoveMediaBetweenGroupsCommand)
@dataclass
class MoveMediaBetweenGroupsCommandHandler(HandlerProtocol):
    media_service: MediaService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: MoveMediaBetweenGroupsCommand) -> None:
        async with self.unit_of_work_factory.create() as uow:
            await self.media_service.move_media_between_groups(
                uow.session,
                media_ids=command.media_ids,
                from_group=command.from_group_id,
                to_group_ids=command.to_group_ids,
            )
