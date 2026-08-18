from typing import List

from domain.entities import GroupEntity
from domain.repositories.group_repo import IGroupRepository


class GroupService:

    def __init__(self, group_repo: IGroupRepository):
        self.group_repo = group_repo

    async def reorder_groups(self, session, ordered_ids: List[int]):
        all_group_ids = await self.group_repo.get_all_ids(session)
        if set(ordered_ids) != set(all_group_ids):
            raise ValueError("排序列表必须包含且仅包含全部分组")
        new_position_map = {gid: (i + 1) * 1000 for i, gid in enumerate(ordered_ids)}
        await self.group_repo.update_positions(session, position_map=new_position_map)

    async def merge_groups(self, session, *, target: GroupEntity, source_ids: List[int]):
        group_ids = [target.id] + source_ids
        all_members_map = await self.group_repo.get_group_members_map(session, group_ids=group_ids)
        target.sync_members(member_ids=all_members_map.get(target.id, []))
        for source_id in source_ids:
            target.add_members(media_ids=[member.media_id for member in all_members_map.get(source_id, [])])
        await self.group_repo.save(session, group=target)
        await self.group_repo.delete_many(session, group_ids=source_ids)

    async def clear_groups(self, session, *, group_ids: list[int]):
        groups = await self.group_repo.get_many(session, group_ids=group_ids)
        for group in groups:
            group.clear_members()
            await self.group_repo.save(session, group=group)
