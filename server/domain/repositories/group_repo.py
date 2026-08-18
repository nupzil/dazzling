from abc import ABC, abstractmethod
from typing import Optional

from domain.entities import GroupEntity
from domain.value_objects import GroupMember


class IGroupRepository(ABC):
    # --- 查询 ---
    @abstractmethod
    async def get(self, session, *, group_id: int) -> Optional[GroupEntity]: ...

    @abstractmethod
    async def get_many(self, session, *, group_ids: list[int]) -> list[GroupEntity]: ...

    async def get_all_ids(self, session) -> list[int]: ...

    @abstractmethod
    async def get_max_position(self, session) -> int: ...

    @abstractmethod
    async def exists(self, session, *, group_id: int) -> bool: ...

    @abstractmethod
    async def exists_by_name(self, session, *, group_name: str) -> bool: ...

    # --- 持久化 ---
    @abstractmethod
    async def insert(self, session, *, entity: GroupEntity) -> GroupEntity: ...

    @abstractmethod
    async def save(self, session, *, group: GroupEntity) -> None: ...

    @abstractmethod
    async def delete(self, session, *, group_id: int) -> None: ...

    @abstractmethod
    async def delete_many(self, session, *, group_ids: list[int]) -> None: ...

    # --- 排序 & 合并 ---
    @abstractmethod
    async def update_positions(self, session, *, position_map: dict[int, int]) -> None: ...

    # --- members ---
    @abstractmethod
    async def get_members(self, session, *, group_id: int) -> list[GroupMember]: ...

    @abstractmethod
    async def get_group_members_map(self, session, *, group_ids: list[int]) -> dict[int, list[GroupMember]]: ...

    @abstractmethod
    async def get_group_members_max_position(self, session, *, group_ids: list[int]) -> dict[int, int]: ...

    @abstractmethod
    async def get_group_media_map(self, session, *, media_ids: list[int]) -> list[tuple[int, list[int]]]: ...

    @abstractmethod
    async def bulk_update_member_positions(self, session, *, update_data: list[dict]): ...
