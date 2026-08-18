from dataclasses import dataclass

from domain.events.events import MediaTrashedEvent
from domain.repositories.media_repo import IMediaRepository
from core import register_command_handler, HandlerProtocol
from application.contracts.commands import (
    FavoriteMediaCommand, UnfavoriteMediaCommand,
    ArchiveMediaCommand, RestoreMediaCommand, EmptyTrashCommand, MarkDeletedCommand,
    RestoreAllMediaInTrashCommand, UpdateMediaBasicInfoCommand
)
from domain.services import MediaService
from infrastructure.messaging.interfaces.eventbus import EventBus
from infrastructure.persistence.unit_of_work import UnitOfWorkFactory
from shared.exceptions import NotFoundError


@register_command_handler(UpdateMediaBasicInfoCommand)
@dataclass
class UpdateMediaBasicInfoCommandHandler(HandlerProtocol):
    media_repo: IMediaRepository
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: UpdateMediaBasicInfoCommand) -> None:
        async with self.unit_of_work_factory.create() as uow:
            entity = await self.media_repo.get(session=uow.session, media_id=command.media_id)
            if not entity:
                raise NotFoundError(f"找不到对应的 Media {command.media_id}")
            entity.update_description(description=command.description)
            await self.media_repo.save(session=uow.session, media=entity)


@register_command_handler(FavoriteMediaCommand)
@dataclass
class FavoriteMediaCommandHandler(HandlerProtocol):
    media_service: MediaService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: FavoriteMediaCommand) -> None:
        if not command.media_ids:
            return
        async with self.unit_of_work_factory.create() as uow:
            await self.media_service.favorite(uow.session, media_ids=command.media_ids)


@register_command_handler(UnfavoriteMediaCommand)
@dataclass
class UnfavoriteMediaCommandHandler(HandlerProtocol):
    media_service: MediaService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: UnfavoriteMediaCommand) -> None:
        if not command.media_ids:
            return
        async with self.unit_of_work_factory.create() as uow:
            await self.media_service.unfavorite(uow.session, media_ids=command.media_ids)


@register_command_handler(ArchiveMediaCommand)
@dataclass
class ArchiveMediaCommandHandler(HandlerProtocol):
    event_bus: EventBus
    media_repo: IMediaRepository
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: ArchiveMediaCommand) -> None:
        async with self.unit_of_work_factory.create() as uow:
            await self.media_repo.trash(uow.session, media_ids=command.media_ids)
            await self.event_bus.publish(MediaTrashedEvent(media_ids=command.media_ids))


@register_command_handler(RestoreMediaCommand)
@dataclass
class RestoreMediaCommandHandler(HandlerProtocol):
    media_service: MediaService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: RestoreMediaCommand) -> None:
        if not command.media_ids:
            return
        async with self.unit_of_work_factory.create() as uow:
            # todo 这里应该检查下是否全部的 media_id 都是在回收站内的, 否则它们在分组内的排序会乱
            await self.media_service.restore(uow.session, media_ids=command.media_ids)


@register_command_handler(RestoreAllMediaInTrashCommand)
@dataclass
class RestoreAllMediaInTrashCommandHandler(HandlerProtocol):
    media_repo: IMediaRepository
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: RestoreAllMediaInTrashCommand) -> None:
        async with self.unit_of_work_factory.create() as uow:
            all_media_ids = await self.media_repo.get_all_trashed_media(uow.session)
            await self.media_service.restore(uow.session, media_ids=all_media_ids)


@register_command_handler(MarkDeletedCommand)
@dataclass
class MarkDeletedCommandHandler(HandlerProtocol):
    media_repo: IMediaRepository
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: MarkDeletedCommand) -> None:
        async with self.unit_of_work_factory.create() as uow:
            await self.media_repo.mark_deleted(uow.session, media_ids=command.media_ids)


@register_command_handler(EmptyTrashCommand)
@dataclass
class EmptyTrashCommandHandler(HandlerProtocol):
    media_repo: IMediaRepository
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: EmptyTrashCommand) -> None:
        async with self.unit_of_work_factory.create() as uow:
            await self.media_repo.clean_trash(uow.session)
