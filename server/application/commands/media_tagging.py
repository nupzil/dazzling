from dataclasses import dataclass

from application.contracts.commands.media import (
    SetMediaTagsCommand, AttachTagsToMediaCommand, DetachTagsFromMediaCommand, MoveMediaBetweenTagsCommand
)
from core import HandlerProtocol
from domain.services import MediaService
from infrastructure.framework.decorators.decorator import register_command_handler
from infrastructure.persistence.unit_of_work import UnitOfWorkFactory


@register_command_handler(SetMediaTagsCommand)
@dataclass
class SetMediaTagsCommandHandler(HandlerProtocol):
    media_service: MediaService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: SetMediaTagsCommand) -> None:
        async with self.unit_of_work_factory.create() as uow:
            await self.media_service.replace_media_tags(uow.session, media_id=command.media_id, tag_ids=command.tag_ids)


@register_command_handler(AttachTagsToMediaCommand)
@dataclass
class AttachTagsToMediaCommandHandler(HandlerProtocol):
    media_service: MediaService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: AttachTagsToMediaCommand) -> None:
        if not command.media_ids or not command.tag_ids:
            return
        async with self.unit_of_work_factory.create() as uow:
            await self.media_service.add_tags_to_media(
                uow.session,
                tag_ids=command.tag_ids,
                media_ids=command.media_ids,
            )


@register_command_handler(DetachTagsFromMediaCommand)
@dataclass
class DetachTagsFromMediaCommandHandler(HandlerProtocol):
    media_service: MediaService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: DetachTagsFromMediaCommand) -> None:
        if not command.media_ids or not command.tag_ids:
            return
        async with self.unit_of_work_factory.create() as uow:
            await self.media_service.remove_tags_from_media(
                uow.session,
                tag_ids=command.tag_ids,
                media_ids=command.media_ids,
            )


@register_command_handler(MoveMediaBetweenTagsCommand)
@dataclass
class MoveMediaBetweenTagsCommandHandler(HandlerProtocol):
    media_service: MediaService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: MoveMediaBetweenTagsCommand) -> None:
        if not command.media_ids or not command.to_tag_ids:
            return
        async with self.unit_of_work_factory.create() as uow:
            await self.media_service.move_media_between_tags(
                uow.session,
                to_tags=command.to_tag_ids,
                from_tag=command.from_tag_id,
                media_ids=command.media_ids
            )
