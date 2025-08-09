from dataclasses import dataclass

from application.contracts.commands.media import RestoreAllTrashCommand, DeleteTrashItemsCommand
from domain.services import TrashService
from core import register_command_handler, HandlerProtocol
from infrastructure.persistence.unit_of_work import UnitOfWorkFactory
from application.contracts.commands import MoveToTrashCommand, RestoreTrashItemsCommand, DeleteAllTrashCommand


@register_command_handler(MoveToTrashCommand)
@dataclass
class MoveToTrashCommandHandler(HandlerProtocol):
    trash_service: TrashService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: MoveToTrashCommand) -> None:
        async with self.unit_of_work_factory.create() as uow:
            await self.trash_service.move_to_trash(session=uow.session, command=command)


@register_command_handler(RestoreTrashItemsCommand)
@dataclass
class RestoreFromTrashCommandHandler(HandlerProtocol):
    trash_service: TrashService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: RestoreTrashItemsCommand) -> None:
        async with self.unit_of_work_factory.create() as uow:
            await self.trash_service.restore_trash_items(session=uow.session, command=command)


@register_command_handler(RestoreAllTrashCommand)
@dataclass
class RestoreAllTrashCommandHandler(HandlerProtocol):
    trash_service: TrashService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: RestoreAllTrashCommand) -> None:
        async with self.unit_of_work_factory.create() as uow:
            await self.trash_service.restore_from_trash(session=uow.session)


@register_command_handler(DeleteTrashItemsCommand)
@dataclass
class DeleteTrashItemsCommandHandler(HandlerProtocol):
    trash_service: TrashService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: DeleteTrashItemsCommand) -> None:
        async with self.unit_of_work_factory.create() as uow:
            await self.trash_service.delete_trash_items(session=uow.session, command=command)


@register_command_handler(DeleteAllTrashCommand)
@dataclass
class CleanTrashCommandHandler(HandlerProtocol):
    trash_service: TrashService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: DeleteAllTrashCommand) -> None:
        async with self.unit_of_work_factory.create() as uow:
            await self.trash_service.clean_trash(session=uow.session)
