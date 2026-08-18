from dataclasses import dataclass

from sqlalchemy import select

from domain.entities import GroupEntity
from domain.repositories.group_repo import IGroupRepository
from domain.repositories.media_repo import IMediaRepository
from infrastructure.persistence.models import Group, Media, MediaGroupAssociation
from shared.exceptions import NotFoundError


@dataclass
class MediaService:
    media_repo: IMediaRepository
    group_repo: IGroupRepository

    # ---------------------------- 状态管理 ----------------------------
    async def favorite(self, session, media_ids: list[int]):
        if not media_ids:
            return
        invalid_exists = await self.media_repo.get_unmodifiable_ids(session, media_ids=media_ids)
        if invalid_exists:
            raise PermissionError("存在不可修改的项目（已删除或在回收站），操作已中止。")
        await self.media_repo.favorite(session, media_ids=media_ids)

    async def unfavorite(self, session, media_ids: list[int]):
        if not media_ids:
            return
        invalid_exists = await self.media_repo.get_unmodifiable_ids(session, media_ids=media_ids)
        if invalid_exists:
            raise PermissionError("存在不可修改的项目（已删除或在回收站），操作已中止。")
        await self.media_repo.unfavorite(session, media_ids=media_ids)

    # ---------------------------- 标签关系 ----------------------------

    async def add_tags_to_media(self, session, media_ids: list[int], tag_ids: list[int]):
        invalid_exists = await self.media_repo.get_unmodifiable_ids(session, media_ids=media_ids)
        if invalid_exists:
            raise PermissionError("存在不可修改的项目（已删除或在回收站），操作已中止。")
        await self.media_repo.attach_tags(session, media_ids=media_ids, tag_ids=tag_ids)

    async def replace_media_tags(self, session, media_id: int, tag_ids: list[int]):
        entity = await self.media_repo.get(session=session, media_id=media_id)
        if not entity:
            raise NotFoundError(f"找不到对应的 Media {media_id}")
        # 检查是否允许修改
        entity.validate_modifiable()
        await self.media_repo.clear_tags(session, media_ids=[media_id])
        await self.media_repo.attach_tags(session, media_ids=[media_id], tag_ids=tag_ids)

    async def remove_tags_from_media(self, session, media_ids: list[int], tag_ids: list[int]):
        # 需要先统一检查所有的媒体是否是可修改的.
        invalid_exists = await self.media_repo.get_unmodifiable_ids(session, media_ids=media_ids)
        if invalid_exists:
            raise PermissionError("存在不可修改的项目（已删除或在回收站），操作已中止。")
        await self.media_repo.detach_tags(session, media_ids=media_ids, tag_ids=tag_ids)

    async def move_media_between_tags(self, session, media_ids: list[int], from_tag: int, to_tags: list[int]):
        # 需要先统一检查所有的媒体是否是可修改的.
        invalid_exists = await self.media_repo.get_unmodifiable_ids(session, media_ids=media_ids)
        if invalid_exists:
            raise PermissionError("存在不可修改的项目（已删除或在回收站），操作已中止。")
        await self.media_repo.detach_tags(session, media_ids=media_ids, tag_ids=[from_tag])
        await self.media_repo.attach_tags(session, media_ids=media_ids, tag_ids=to_tags)

    # ---------------------------- 分组关系 ----------------------------

    async def add_media_to_groups(self, session, media_ids: list[int], group_ids: list[int]):
        # 需要先统一检查所有的媒体是否是可修改的.
        invalid_exists = await self.media_repo.get_unmodifiable_ids(session, media_ids=media_ids)
        if invalid_exists:
            raise PermissionError("存在不可修改的项目（已删除或在回收站），操作已中止。")
        # 这个操作可能涉及分组的封面变化的
        entities = await self.group_repo.get_many(session, group_ids=group_ids)
        all_members_map = await self.group_repo.get_group_members_map(session, group_ids=group_ids)

        for entity in entities:
            entity.sync_members(all_members_map.get(entity.id, []))
            entity.add_members(media_ids=media_ids)
            await self.group_repo.save(session, group=entity)

    async def replace_media_groups(self, session, media_id: int, group_ids: list[int]):
        entity = await self.media_repo.get(session=session, media_id=media_id)
        if not entity:
            raise NotFoundError(f"找不到对应的 Media {media_id}")
        # 检查是否允许修改
        entity.validate_modifiable()
        # 其他业务流程
        current_group_ids = await self.media_repo.get_group_ids(session, media_id=media_id)
        target_set = set(group_ids)
        current_set = set(current_group_ids)

        ids_to_add = list(target_set - current_set)
        ids_to_remove = list(current_set - target_set)

        if ids_to_remove:
            remove_entities = await self.group_repo.get_many(session, group_ids=ids_to_remove)
            remove_members_map = await self.group_repo.get_group_members_map(session, group_ids=ids_to_remove)
            for entity in remove_entities:
                entity.sync_members(remove_members_map.get(entity.id, []))
                entity.remove_members([media_id])
                await self.group_repo.save(session, group=entity)

        if ids_to_add:
            add_entities = await self.group_repo.get_many(session, group_ids=ids_to_add)
            add_members_map = await self.group_repo.get_group_members_map(session, group_ids=ids_to_add)
            for entity in add_entities:
                entity.sync_members(add_members_map.get(entity.id, []))
                entity.add_members([media_id])
                await self.group_repo.save(session, group=entity)

    async def remove_media_from_groups(self, session, media_ids: list[int], group_ids: list[int]):
        # 需要先统一检查所有的媒体是否是可修改的.
        invalid_exists = await self.media_repo.get_unmodifiable_ids(session, media_ids=media_ids)
        if invalid_exists:
            raise PermissionError("存在不可修改的项目（已删除或在回收站），操作已中止。")

        entities = await self.group_repo.get_many(session, group_ids=group_ids)
        all_members_map = await self.group_repo.get_group_members_map(session, group_ids=group_ids)

        for entity in entities:
            entity.sync_members(all_members_map.get(entity.id, []))
            entity.remove_members(media_ids=media_ids)
            await self.group_repo.save(session, group=entity)

    async def move_media_between_groups(self, session, media_ids: list[int], from_group: int, to_group_ids: list[int]):
        media_ids = list(set(media_ids))
        target_ids = [tid for tid in set(to_group_ids) if tid != from_group]
        if not media_ids or not target_ids:
            return
        # 需要先统一检查所有的媒体是否是可修改的.
        invalid_exists = await self.media_repo.get_unmodifiable_ids(session, media_ids=media_ids)
        if invalid_exists:
            raise PermissionError("存在不可修改的项目（已删除或在回收站），操作已中止。")

        all_group_ids = [from_group] + target_ids
        all_members_map = await self.group_repo.get_group_members_map(session, group_ids=all_group_ids)
        source_entity = await self.group_repo.get(session, group_id=from_group)
        if not source_entity:
            raise NotFoundError(f"找不到对应的源分组: {from_group}")

        source_entity.sync_members(all_members_map.get(from_group, []))
        source_entity.remove_members(media_ids=media_ids)
        await self.group_repo.save(session, group=source_entity)

        add_entities = await self.group_repo.get_many(session, group_ids=target_ids)
        for entity in add_entities:
            entity.sync_members(all_members_map.get(entity.id, []))
            entity.add_members(media_ids=media_ids)
            await self.group_repo.save(session, group=entity)

    # 恢复这个操作挺复杂的, 调用方先查出所有回收站内的媒体吧, 方便复用
    async def restore(self, session, media_ids: list[int]):
        if len(media_ids) != len(set(media_ids)):
            raise ValueError("存在重复数据")
        # 先进行分组 position 的恢复, 插入到分组的最后
        group_media_map = await self.group_repo.get_group_media_map(session, media_ids=media_ids)
        if not group_media_map:
            return
        all_group_ids = [e[0] for e in group_media_map]
        max_pos_map = await self.group_repo.get_group_members_max_position(session, group_ids=all_group_ids)
        all_updates = []
        for g_id, m_ids in group_media_map:
            current_max = max_pos_map.get(g_id) or 0
            group_updates = GroupEntity.calculate_restore_positions(
                group_id=g_id,
                media_ids=m_ids,
                current_max_pos=current_max,
            )
            all_updates.extend(group_updates)
        if all_updates:
            await self.group_repo.bulk_update_member_positions(session, update_data=all_updates)

        # 移出回收站
        await self.media_repo.restore(session, media_ids=media_ids)

