from abc import abstractmethod, ABC
from typing import Optional

from domain.entities import MediaEntity


class IMediaRepository(ABC):

    @abstractmethod
    async def exists(self, session, *, media_id: int) -> bool: ...

    @abstractmethod
    async def exists_by_sha1(self, session, *, sha1: str) -> bool: ...

    @abstractmethod
    async def get(self, session, *, media_id: int) -> Optional[MediaEntity]: ...

    @abstractmethod
    async def get_many(self, session, *, media_ids: list[int]) -> list[MediaEntity]: ...

    @abstractmethod
    async def save(self, session, *, media: MediaEntity) -> None: ...

    @abstractmethod
    async def delete(self, session, *, media_ids: list[int]) -> None: ...

    # ------------------------ 状态 ------------------------

    @abstractmethod
    async def is_modifiable(self, session, *, media_id: int) -> bool: ...

    @abstractmethod
    async def get_unmodifiable_ids(self, session, *, media_ids: list[int]) -> set[int]: ...

    @abstractmethod
    async def get_all_trashed_media(self, session) -> list[int]: ...

    # 将媒体移动到回收站中
    @abstractmethod
    async def trash(self, session, *, media_ids: list[int]) -> None: ...

    # 将媒体从回收站中恢复 -  如果传入 None 则恢复全部
    @abstractmethod
    async def restore(self, session, *, media_ids: Optional[list[int]] = None) -> None: ...

    # 将选定的媒体添加到收藏中
    @abstractmethod
    async def favorite(self, session, *, media_ids: list[int]) -> None: ...

    # 取消收藏指定的媒体
    @abstractmethod
    async def unfavorite(self, session, *, media_ids: list[int]) -> None: ...

    # 清空回收站 - (标记为已删除)
    @abstractmethod
    async def clean_trash(self, session) -> None: ...

    # 将选定的媒体标记为已删除
    @abstractmethod
    async def mark_deleted(self, session, *, media_ids: list[int]) -> None: ...

    # ------------------------ 关系 ------------------------

    # 获取指定媒体下的所有标签
    @abstractmethod
    async def get_tag_ids(self, session, *, media_id: int) -> list[int]: ...

    # 获取指定媒体下的所有分组
    @abstractmethod
    async def get_group_ids(self, session, *, media_id: int) -> list[int]: ...

    # 为所有媒体添加指定标签
    @abstractmethod
    async def attach_tags(self, session, *, media_ids: list[int], tag_ids: list[int]) -> None: ...

    # 删除所有媒体的指定标签
    @abstractmethod
    async def detach_tags(self, session, *, media_ids: list[int], tag_ids: list[int]) -> None: ...

    # 删除 media 的所有 tags
    @abstractmethod
    async def clear_tags(self, session, *, media_ids: list[int]) -> None: ...


