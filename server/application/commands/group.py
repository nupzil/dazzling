from dataclasses import dataclass
from typing import Optional

from application.contracts.commands.group import SortGroupMembersCommand
from domain.entities import GroupEntity
from core import register_command_handler, HandlerProtocol
from domain.repositories.media_repo import IMediaRepository
from domain.services.group_service import GroupService
from infrastructure.persistence.unit_of_work import UnitOfWorkFactory
from domain.repositories.group_repo import IGroupRepository
from shared.exceptions import AlreadyExistsError, NotFoundError
from application.contracts.commands import (
    CreateGroupCommand,
    UpdateGroupProfileCommand,
    DeleteGroupsCommand,
    MoveGroupMemberCommand,
    ReorderGroupsCommand,
    ClearGroupMembersCommand,
    SetGroupCoverMediaCommand, RemoveMembersFromGroupCommand, AddMembersToGroupCommand,
    MergeGroupsCommand,
)


@register_command_handler(CreateGroupCommand)
@dataclass
class CreateGroupCommandHandler(HandlerProtocol):
    group_repo: IGroupRepository
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: CreateGroupCommand) -> int:
        async with self.unit_of_work_factory.create() as uow:
            entity = GroupEntity.create(name=command.name, description=command.description, position=0)
            if await self.group_repo.exists_by_name(uow.session, group_name=entity.name):
                raise AlreadyExistsError(f"分组名已存在 {entity.name}")
            max_pos = await self.group_repo.get_max_position(uow.session)
            entity.position = max_pos + 1000
            entity.mark_persisted()
            entity = await self.group_repo.insert(uow.session, entity=entity)
            return entity.id


@register_command_handler(UpdateGroupProfileCommand)
@dataclass
class UpdateGroupProfileCommandHandler(HandlerProtocol):
    group_repo: IGroupRepository
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: UpdateGroupProfileCommand) -> None:
        async with self.unit_of_work_factory.create() as uow:
            entity: Optional[GroupEntity] = await self.group_repo.get(session=uow.session, group_id=command.group_id)
            if not entity:
                raise NotFoundError(f"分组 ID {command.group_id} 不存在")

            # 避免新的 name 与自身相同的问题
            if command.name and command.name != entity.name:
                if await self.group_repo.exists_by_name(uow.session, group_name=command.name):
                    raise AlreadyExistsError(f"分组名称 '{command.name}' 已存在")

            # name 与 description 任意可为 None
            entity.update_profile(name=command.name, description=command.description)

            await self.group_repo.save(uow.session, group=entity)


@register_command_handler(SetGroupCoverMediaCommand)
@dataclass
class SetGroupCoverMediaCommandHandler(HandlerProtocol):
    group_repo: IGroupRepository
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: SetGroupCoverMediaCommand) -> None:
        async with self.unit_of_work_factory.create() as uow:
            entity: Optional[GroupEntity] = await self.group_repo.get(session=uow.session, group_id=command.group_id)
            members = await self.group_repo.get_members(uow.session, group_id=command.group_id)
            entity.sync_members(member_ids=members)
            entity.set_cover(media_id=command.cover_id)
            await self.group_repo.save(uow.session, group=entity)


@register_command_handler(DeleteGroupsCommand)
@dataclass
class DeleteGroupsCommandHandler(HandlerProtocol):
    group_repo: IGroupRepository
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: DeleteGroupsCommand) -> None:
        if not command.group_ids:
            return
        async with self.unit_of_work_factory.create() as uow:
            await self.group_repo.delete_many(uow.session, group_ids=command.group_ids)


@register_command_handler(MergeGroupsCommand)
@dataclass
class MergeGroupsCommandHandler(HandlerProtocol):
    group_repo: IGroupRepository
    group_service: GroupService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: MergeGroupsCommand) -> None:
        if not command.source_ids:
            return
        async with self.unit_of_work_factory.create() as uow:
            entity = await self.group_repo.get(session=uow.session, group_id=command.target_id)
            if not entity:
                raise NotFoundError(f"目标分组 {command.target_id} 不存在")
            await self.group_service.merge_groups(uow.session, target=entity, source_ids=command.source_ids)


@register_command_handler(AddMembersToGroupCommand)
@dataclass
class AddMembersToGroupCommandHandler(HandlerProtocol):
    group_repo: IGroupRepository
    media_repo: IMediaRepository
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: AddMembersToGroupCommand) -> None:
        if not command.media_ids:
            return
        async with self.unit_of_work_factory.create() as uow:
            entity: Optional[GroupEntity] = await self.group_repo.get(session=uow.session, group_id=command.group_id)
            if not entity:
                raise NotFoundError(f"分组 {command.group_id} 不存在")
            invalid_exists = await self.media_repo.get_unmodifiable_ids(uow.session, media_ids=command.media_ids)
            if invalid_exists:
                raise PermissionError("存在不可修改的项目（已删除或在回收站），操作已中止。")
            members = await self.group_repo.get_members(uow.session, group_id=command.group_id)
            entity.sync_members(member_ids=members)
            entity.add_members(media_ids=command.media_ids)
            await self.group_repo.save(uow.session, group=entity)


@register_command_handler(RemoveMembersFromGroupCommand)
@dataclass
class RemoveMembersFromGroupCommandHandler(HandlerProtocol):
    group_repo: IGroupRepository
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: RemoveMembersFromGroupCommand) -> None:
        if not command.media_ids:
            return
        async with self.unit_of_work_factory.create() as uow:
            entity = await self.group_repo.get(session=uow.session, group_id=command.group_id)
            if not entity:
                raise NotFoundError(f"分组 {command.group_id} 不存在")
            members = await self.group_repo.get_members(uow.session, group_id=command.group_id)
            entity.sync_members(member_ids=members)
            entity.remove_members(media_ids=command.media_ids)
            await self.group_repo.save(uow.session, group=entity)


@register_command_handler(ClearGroupMembersCommand)
@dataclass
class ClearGroupMembersCommandHandler(HandlerProtocol):
    group_service: GroupService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: ClearGroupMembersCommand) -> None:
        if not command.group_ids:
            return
        async with self.unit_of_work_factory.create() as uow:
            await self.group_service.clear_groups(uow.session, group_ids=command.group_ids)


@register_command_handler(ReorderGroupsCommand)
@dataclass
class ReorderGroupsCommandHandler(HandlerProtocol):
    group_service: GroupService
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: ReorderGroupsCommand) -> None:
        if not command.ordered_ids:
            return
        async with self.unit_of_work_factory.create() as uow:
            await self.group_service.reorder_groups(uow.session, ordered_ids=command.ordered_ids)


@register_command_handler(MoveGroupMemberCommand)
@dataclass
class MoveGroupMemberCommandHandler(HandlerProtocol):
    group_repo: IGroupRepository
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: MoveGroupMemberCommand) -> None:
        async with self.unit_of_work_factory.create() as uow:
            entity = await self.group_repo.get(session=uow.session, group_id=command.group_id)
            if not entity:
                raise NotFoundError(f"分组 {command.group_id} 不存在")
            members = await self.group_repo.get_members(uow.session, group_id=command.group_id)
            entity.sync_members(member_ids=members)
            entity.move_member(command.media_id, prev_id=command.prev_id, next_id=command.next_id)
            await self.group_repo.save(uow.session, group=entity)


@register_command_handler(SortGroupMembersCommand)
@dataclass
class SortGroupMembersCommandHandler(HandlerProtocol):
    group_repo: IGroupRepository
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, command: SortGroupMembersCommand) -> None:
        if not command.ordered_ids:
            return
        async with self.unit_of_work_factory.create() as uow:
            entity = await self.group_repo.get(uow.session, group_id=command.group_id)
            if not entity:
                raise NotFoundError(f"分组 {command.group_id} 不存在")
            members = await self.group_repo.get_members(uow.session, group_id=command.group_id)
            entity.sync_members(members)
            entity.reorder_members(command.ordered_ids)
            await self.group_repo.save(uow.session, group=entity)
