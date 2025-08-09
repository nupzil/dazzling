from dataclasses import dataclass

from domain.services import GroupService
from core import register_command_handler, HandlerProtocol
from infrastructure.persistence.unit_of_work import UnitOfWorkFactory
from application.contracts.commands import (
    CreateGroupCommand,
    UpdateGroupCommand,
    DeleteGroupCommand,
    ReorderGroupMediaCommand,
    ReorderGroupCommand,
    EmptyGroupCommand,
    AddMediaToGroupCommand,
    RemoveMediaFromGroupCommand,
)


@register_command_handler(UpdateGroupCommand)
@dataclass
class UpdateGroupCommandHandler(HandlerProtocol):
    group_service: GroupService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: UpdateGroupCommand) -> None:
        async with self.unit_of_work_factory.create() as uow:
            await self.group_service.update(session=uow.session, command=command)


@register_command_handler(CreateGroupCommand)
@dataclass
class CreateGroupCommandHandler(HandlerProtocol):
    group_service: GroupService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: CreateGroupCommand) -> int:
        async with self.unit_of_work_factory.create() as uow:
            return await self.group_service.create(session=uow.session, command=command)


@register_command_handler(DeleteGroupCommand)
@dataclass
class DeleteGroupCommandHandler(HandlerProtocol):
    group_service: GroupService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: DeleteGroupCommand) -> None:
        async with self.unit_of_work_factory.create() as uow:
            await self.group_service.delete(session=uow.session, command=command)


@register_command_handler(AddMediaToGroupCommand)
@dataclass
class AddMediasToGroupCommandHandler:
    group_service: GroupService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: AddMediaToGroupCommand) -> None:
        async with self.unit_of_work_factory.create() as uow:
            await self.group_service.add_medias(session=uow.session, command=command)


@register_command_handler(RemoveMediaFromGroupCommand)
@dataclass
class RemoveMediasFromGroupCommandHandler(HandlerProtocol):
    group_service: GroupService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: RemoveMediaFromGroupCommand) -> None:
        async with self.unit_of_work_factory.create() as uow:
            await self.group_service.remove_medias(session=uow.session, command=command)


@register_command_handler(ReorderGroupMediaCommand)
@dataclass
class ReorderMediasCommandHandler(HandlerProtocol):
    group_service: GroupService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: ReorderGroupMediaCommand) -> None:
        async with self.unit_of_work_factory.create() as uow:
            await self.group_service.reorder_medias(session=uow.session, command=command)


@register_command_handler(ReorderGroupCommand)
@dataclass
class ReorderGroupsCommandHandler(HandlerProtocol):
    group_service: GroupService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: ReorderGroupCommand) -> None:
        async with self.unit_of_work_factory.create() as uow:
            await self.group_service.reorder_groups(session=uow.session, command=command)


@register_command_handler(EmptyGroupCommand)
@dataclass
class ClearGroupCommandHandler(HandlerProtocol):
    group_service: GroupService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: EmptyGroupCommand) -> None:
        async with self.unit_of_work_factory.create() as uow:
            await self.group_service.remove_all_medias_from_group(session=uow.session, command=command)
