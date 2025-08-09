from typing import Optional
from collections import Counter
from sqlalchemy.ext.asyncio import AsyncSession

from application.contracts.commands import (
    UpdateGroupCommand,
    DeleteGroupCommand,
    CreateGroupCommand,
    AddMediaToGroupCommand,
    RemoveMediaFromGroupCommand,
    ReorderGroupMediaCommand,
    ReorderGroupCommand,
    EmptyGroupCommand,
)
from domain.entities.group import GroupEntity
from shared.exceptions import InvalidOperationError, NotFoundError, AlreadyExistsError
from domain.value_objects.media_identifier import MediaIdentifier
from infrastructure.persistence.repositories import GroupRepository, MediaRepository


class GroupService:
    async def create(self, *, session: AsyncSession, command: CreateGroupCommand) -> int:
        new_name = GroupEntity.normalize_and_validate_name(command.name)

        if await GroupRepository.contains_by_name(session, group_name=new_name):
            raise AlreadyExistsError(f"分组名已存在 {new_name}")

        if command.cover_id:
            media_identifier = MediaIdentifier(id=command.cover_id)
            if not await MediaRepository.contains(session, identifier=media_identifier):
                raise NotFoundError(f"封面对应媒体文件不存在 {command.cover_id}")

        entity = GroupEntity(
            position=0, name=new_name, cover_id=command.cover_id, description=command.description or ""
        )
        """
        id 是自增主键，插入时将 position 设置为 id 的值，后面的 position 只是交换
        这样能保证插入时 position 不会重复，并且插入的是最大的
        """
        entity = await GroupRepository.insert(session, entity=entity)
        entity.position = entity.id
        await GroupRepository.update(session, group=entity)
        return entity.id

    async def update(self, *, session: AsyncSession, command: UpdateGroupCommand) -> None:
        entity: Optional[GroupEntity] = await GroupRepository.get_by_id(session=session, group_id=command.group_id)
        if not entity:
            raise NotFoundError(f"找不到对应的分组 {command.group_id}")

        if command.name:
            # 先更新，内部会进行校验处理，失败直接异常，没有传播，也不会污染
            entity.update(name=command.name)
            if await GroupRepository.contains_by_name(session, group_name=entity.name):
                raise AlreadyExistsError(f"分组名已存在 {command.name}")

        if command.description:
            entity.update(description=command.description)

        if command.cover_id:
            media_identifier = MediaIdentifier(id=command.cover_id)
            if not await MediaRepository.contains(session, identifier=media_identifier):
                raise NotFoundError(f"封面对应媒体文件不存在 {command.cover_id}")

            entity.update(cover_id=command.cover_id)

        await GroupRepository.update(session, group=entity)

    async def delete(self, *, session: AsyncSession, command: DeleteGroupCommand) -> None:
        if not await GroupRepository.contains(session, group_id=command.group_id):
            return

        await GroupRepository.delete(session, group_id=command.group_id)

    async def add_medias(self, *, session: AsyncSession, command: AddMediaToGroupCommand) -> None:
        if not await GroupRepository.contains(session, group_id=command.group_id):
            raise NotFoundError(f"找不到对应的分组 {command.group_id}")

        media_ids = await GroupRepository.get_medias_not_in_group(
            session, group_id=command.group_id, media_ids=command.media_ids
        )
        if not media_ids:
            return
        await GroupRepository.bulk_add_medias(session, group_id=command.group_id, media_ids=media_ids)

    async def remove_medias(self, *, session: AsyncSession, command: RemoveMediaFromGroupCommand) -> None:
        if not command.media_ids:
            return
        if not await GroupRepository.contains(session, group_id=command.group_id):
            raise NotFoundError(f"找不到对应的分组 {command.group_id}")
        await GroupRepository.bulk_remove_medias(session, group_id=command.group_id, media_ids=command.media_ids)

    async def reorder_medias(self, *, session: AsyncSession, command: ReorderGroupMediaCommand) -> None:
        """
        !!! ordered_media_ids 的值是所有发生位置变化的元素 Id，如最后一项移动到第一项，你应该传递全部的 ids 过来，否则只是交换，而不是插入

        对指定 Group 下的部分媒体进行重排序。

        前端仅需传递顺序发生变化的 media ID 子集，按新顺序排列即可。
        例如：原始顺序为 [A, B, C, D, E, F]，若变为 [A, B, D, C, E, F]，
        则仅需传递 [D, C] 即可，当然完整的也行。

        后端会查询这些 media 在当前 Group 中原有的 position，
        并使用交换的策略，实现局部排序，不影响未参与的媒体。
        """
        if not command.ordered_media_ids:
            return

        media_groups = await GroupRepository.get_by_group_and_media_ids(
            session, group_id=command.group_id, media_ids=command.ordered_media_ids
        )

        missing = set(command.ordered_media_ids) - set([m.media_id for m in media_groups])
        if missing:
            raise InvalidOperationError(
                "部分媒体不属于目标分组",
                details={
                    "group_id": command.group_id,
                    "invalid_media_ids": list(missing),
                    "submitted_ids": command.ordered_media_ids,
                },
            )

        counter = Counter(command.ordered_media_ids)
        duplicates = [item for item, count in counter.items() if count > 1]
        if duplicates:
            raise InvalidOperationError(f"排序列表中存在重复 media_id", details={"duplicates": duplicates})

        new_position_map = {mid: media_groups[index].position for index, mid in enumerate(command.ordered_media_ids)}

        await GroupRepository.bulk_update_inner_media_positions(
            session=session,
            group_id=command.group_id,
            media_position_map=new_position_map,
        )

    async def reorder_groups(self, *, session: AsyncSession, command: ReorderGroupCommand) -> None:
        # 注意获取的数据需要排序
        if not command.ordered_ids:
            return

        groups = await GroupRepository.get_by_ids(session, group_ids=command.ordered_ids)

        missing = set(command.ordered_ids) - set([g.id for g in groups])
        if missing:
            raise InvalidOperationError(
                "部分 Group ID 不存在",
                details={
                    "invalid_group_ids": list(missing),
                    "submitted_ids": command.ordered_ids,
                },
            )

        counter = Counter(command.ordered_ids)
        duplicates = [item for item, count in counter.items() if count > 1]
        if duplicates:
            raise InvalidOperationError(f"排序列表中存在重复 group_id: {duplicates}")

        new_position_map = {gid: groups[index].position for index, gid in enumerate(command.ordered_ids)}

        await GroupRepository.bulk_update_positions(session, id_position_map=new_position_map)

    async def remove_all_medias_from_group(self, *, session: AsyncSession, command: EmptyGroupCommand) -> None:
        if not await GroupRepository.contains(session, group_id=command.group_id):
            return

        await GroupRepository.clear_inner_all_media_list(session, group_id=command.group_id)
