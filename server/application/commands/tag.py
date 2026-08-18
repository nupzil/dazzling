from dataclasses import dataclass

from domain.entities import TagEntity
from domain.repositories.tag_repo import ITagRepository
from core import register_command_handler, HandlerProtocol
from domain.services.tag_service import TagService
from infrastructure.persistence.unit_of_work import UnitOfWorkFactory
from application.contracts.commands import (
    CreateTagCommand,
    UpdateTagCommand,
    DeleteTagsCommand,
    MergeTagsCommand,
)
from shared.exceptions import AlreadyExistsError, NotFoundError


@register_command_handler(CreateTagCommand)
@dataclass
class CreateTagCommandHandler(HandlerProtocol):
    tag_repo: ITagRepository
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: CreateTagCommand) -> int:
        entity = TagEntity.create(name=command.name)
        async with self.unit_of_work_factory.create() as uow:
            if await self.tag_repo.exists_by_name(uow.session, tag_name=entity.name):
                raise AlreadyExistsError(f"标签名 '{entity.name}' 已存在")
            await self.tag_repo.insert(uow.session, entity=entity)
            return entity.id


@register_command_handler(UpdateTagCommand)
@dataclass
class UpdateTagCommandHandler(HandlerProtocol):
    tag_repo: ITagRepository
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: UpdateTagCommand) -> None:
        async with self.unit_of_work_factory.create() as uow:
            entity = await self.tag_repo.get(session=uow.session, tag_id=command.tag_id)
            if not entity:
                raise NotFoundError(f"找不到对应的标签: {command.tag_id}")
            entity.rename(new_name=command.name)
            # 只有名字真的改变了才去真正更新
            if not entity.is_dirty:
                return
            if await self.tag_repo.exists_by_name(uow.session, tag_name=entity.name):
                raise AlreadyExistsError(f"标签名 '{entity.name}' 已存在")
            await self.tag_repo.save(uow.session, tag=entity)


@register_command_handler(DeleteTagsCommand)
@dataclass
class DeleteTagsCommandHandler(HandlerProtocol):
    tag_repo: ITagRepository
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: DeleteTagsCommand) -> None:
        async with self.unit_of_work_factory.create() as uow:
            await self.tag_repo.delete_many(uow.session, tag_ids=command.tag_ids)


@register_command_handler(MergeTagsCommand)
@dataclass
class MergeTagsCommandHandler(HandlerProtocol):
    tag_service: TagService
    tag_repo: ITagRepository
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: MergeTagsCommand) -> None:
        target_tag_id = command.target_tag_id
        source_ids = [s for s in set(command.source_tag_ids) if s != target_tag_id]
        if not source_ids:
            return
        async with self.unit_of_work_factory.create() as uow:
            target_tag = await self.tag_repo.exists(uow.session, tag_id=target_tag_id)
            if not target_tag:
                raise NotFoundError(f"Target tag {target_tag_id} not found")
            await self.tag_service.merge_tags(uow.session, source_ids=source_ids, target_id=target_tag_id)


