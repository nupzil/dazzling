from dataclasses import dataclass

from core import register_command_handler, HandlerProtocol
from domain.services.media_service import MediaService
from application.contracts.commands.media import (
    DeleteMediaCommand,
    SetGroupsToMediaCommand,
    AddTagsToMediasCommand,
    AddGroupsToMediasCommand,
    MoveMediaBetweenGroupsCommand,
    MoveMediaBetweenTagsCommand,
)
from infrastructure.persistence.unit_of_work import UnitOfWorkFactory
from application.contracts.commands import (
    UpdateMediaCommand,
    SetTagsToMediaCommand,
    AddTagsToMediaCommand,
    RemoveTagsFromMediaCommand,
)


@register_command_handler(UpdateMediaCommand)
@dataclass
class UpdateMediaCommandHandler(HandlerProtocol):
    media_service: MediaService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: UpdateMediaCommand) -> None:
        async with self.unit_of_work_factory.create() as uow:
            await self.media_service.update(session=uow.session, command=command)


@register_command_handler(DeleteMediaCommand)
@dataclass
class DeleteMediaCommandHandler(HandlerProtocol):
    media_service: MediaService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: DeleteMediaCommand) -> None:
        async with self.unit_of_work_factory.create() as uow:
            await self.media_service.delete(session=uow.session, command=command)


@register_command_handler(SetTagsToMediaCommand)
@dataclass
class SetMediaTagsCommandHandler(HandlerProtocol):
    media_service: MediaService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: SetTagsToMediaCommand) -> None:
        async with self.unit_of_work_factory.create() as uow:
            await self.media_service.set_tags(session=uow.session, command=command)


@register_command_handler(SetGroupsToMediaCommand)
@dataclass
class SetGroupsToMediaCommandHandler(HandlerProtocol):
    media_service: MediaService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: SetGroupsToMediaCommand) -> None:
        async with self.unit_of_work_factory.create() as uow:
            await self.media_service.set_groups(session=uow.session, command=command)


@register_command_handler(AddTagsToMediaCommand)
@dataclass
class AddMediaTagsCommandHandler(HandlerProtocol):
    media_service: MediaService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: AddTagsToMediaCommand) -> None:
        async with self.unit_of_work_factory.create() as uow:
            await self.media_service.add_tags(session=uow.session, command=command)


@register_command_handler(AddTagsToMediasCommand)
@dataclass
class AddTagsToMediasCommandHandler(HandlerProtocol):
    media_service: MediaService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: AddTagsToMediasCommand) -> None:
        async with self.unit_of_work_factory.create() as uow:
            await self.media_service.bulk_add_tags(session=uow.session, command=command)


@register_command_handler(AddGroupsToMediasCommand)
@dataclass
class AddGroupsToMediasCommandHandler(HandlerProtocol):
    media_service: MediaService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: AddGroupsToMediasCommand) -> None:
        async with self.unit_of_work_factory.create() as uow:
            await self.media_service.bulk_add_groups(session=uow.session, command=command)


@register_command_handler(RemoveTagsFromMediaCommand)
@dataclass
class RemoveMediaTagsCommandHandler(HandlerProtocol):
    media_service: MediaService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: RemoveTagsFromMediaCommand) -> None:
        async with self.unit_of_work_factory.create() as uow:
            await self.media_service.remove_tags(session=uow.session, command=command)


@register_command_handler(MoveMediaBetweenTagsCommand)
@dataclass
class MoveMediaBetweenTagsCommandHandler(HandlerProtocol):
    media_service: MediaService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: MoveMediaBetweenTagsCommand) -> None:
        async with self.unit_of_work_factory.create() as uow:
            await self.media_service.move_media_between_tags(session=uow.session, command=command)


@register_command_handler(MoveMediaBetweenGroupsCommand)
@dataclass
class MoveMediaBetweenGroupsCommandHandler(HandlerProtocol):
    media_service: MediaService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: MoveMediaBetweenGroupsCommand) -> None:
        async with self.unit_of_work_factory.create() as uow:
            await self.media_service.move_media_between_groups(session=uow.session, command=command)
