from datetime import datetime
from dataclasses import dataclass
from typing import Optional

from shared.enums import MediaType
from shared.exceptions import InvalidDataError, PermissionDeniedError
from shared.utils.timezone import now_utc


# FIXME 批量操作需要校验是否允许修改（回收站以及准备删除的不可修改）
# 目前新增媒体没有涉及到 description 不需要考虑 init 时校验。
@dataclass
class MediaEntity:
    id: int
    type: MediaType
    content_id: int
    description: str
    is_trashed: bool
    is_favorite: bool
    created_at: datetime
    updated_at: datetime
    trashed_at: Optional[datetime]
    deleted_at: Optional[datetime]
    favorite_at: Optional[datetime]

    def update_description(self, *, description: str):
        if self.is_trashed or self.deleted_at is not None:
            raise PermissionDeniedError("媒体已被删除不可修改")
        description = description.strip()
        if len(description) > 512:
            raise InvalidDataError("媒体描述长度超出限制")

        self.description = description

    def mark_as_favorite(self):
        if self.is_trashed or self.deleted_at is not None:
            raise PermissionDeniedError("媒体已被删除不可修改")
        if not self.is_favorite:
            self.is_favorite = True
            self.favorite_at = now_utc()

    def unmark_as_favorite(self):
        if self.is_trashed or self.deleted_at is not None:
            raise PermissionDeniedError("媒体已被删除不可修改")
        self.is_favorite = False
        self.favorite_at = None

    def move_to_trash(self):
        if self.deleted_at is not None:
            raise PermissionDeniedError("媒体不存在")
        if not self.is_trashed:
            self.is_trashed = True
            self.trashed_at = now_utc()

    def restore_from_trash(self):
        if self.deleted_at is not None:
            raise PermissionDeniedError("媒体不存在")
        self.trashed_at = None
        self.is_trashed = False

    def compute_tag_diff(self, existing: list[int], desired: list[int]) -> tuple[list[int], list[int]]:
        if self.is_trashed or self.deleted_at is not None:
            raise PermissionDeniedError("媒体已被删除不可修改")
        to_add = [x for x in desired if x not in existing]
        to_remove = [x for x in existing if x not in desired]
        return to_add, to_remove
