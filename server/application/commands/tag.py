from dataclasses import dataclass

from application.contracts.commands.tag import RemoveMediaFromTagCommand
from domain.entities import TagEntity
from domain.services import TagService
from domain.value_objects import TagIdentifier
from core import register_command_handler, HandlerProtocol
from infrastructure.persistence.unit_of_work import UnitOfWorkFactory
from application.contracts.commands import (
    CreateTagCommand,
    UpdateTagCommand,
    DeleteTagCommand,
    MergeTagCommand,
)


@register_command_handler(CreateTagCommand)
@dataclass
class CreateTagCommandHandler(HandlerProtocol):
    tag_service: TagService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: CreateTagCommand) -> int:
        async with self.unit_of_work_factory.create() as uow:
            entity: TagEntity = await self.tag_service.create(session=uow.session, name=command.name)
            return entity.id


@register_command_handler(UpdateTagCommand)
@dataclass
class UpdateTagCommandHandler(HandlerProtocol):
    tag_service: TagService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: UpdateTagCommand) -> None:
        async with self.unit_of_work_factory.create() as uow:
            await self.tag_service.update_name(
                session=uow.session,
                tag_id=command.tag_id,
                new_name=command.name,
            )


@register_command_handler(DeleteTagCommand)
@dataclass
class DeleteTagCommandHandler(HandlerProtocol):
    tag_service: TagService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: DeleteTagCommand) -> None:
        async with self.unit_of_work_factory.create() as uow:
            tag_identifier = TagIdentifier(id=command.tag_id)
            await self.tag_service.delete(uow.session, identifier=tag_identifier)


@register_command_handler(MergeTagCommand)
@dataclass
class MergeTagCommandHandler(HandlerProtocol):
    tag_service: TagService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: MergeTagCommand) -> None:
        async with self.unit_of_work_factory.create() as uow:
            await self.tag_service.merge(
                session=uow.session,
                target_identifier=TagIdentifier(id=command.target_tag_id),
                sources_identifiers=[TagIdentifier(id=tag_id) for tag_id in command.source_tag_ids],
            )


@register_command_handler(RemoveMediaFromTagCommand)
@dataclass
class RemoveMediaFromTagCommandHandler(HandlerProtocol):
    tag_service: TagService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: RemoveMediaFromTagCommand) -> None:
        async with self.unit_of_work_factory.create() as uow:
            await self.tag_service.remove_medias(
                session=uow.session, tag_id=command.tag_id, media_ids=command.media_ids
            )
