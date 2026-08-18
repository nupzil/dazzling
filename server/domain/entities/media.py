from datetime import datetime
from dataclasses import dataclass
from typing import Optional

from domain.entities.base import BaseEntity
from shared.enums import MediaType
from shared.utils.timezone import now_utc


@dataclass
class MediaEntity(BaseEntity):
    id: int
    type: MediaType
    content_id: int
    description: str
    file_size: int
    is_trashed: bool
    is_favorite: bool
    created_at: datetime
    updated_at: datetime
    trashed_at: Optional[datetime] = None
    deleted_at: Optional[datetime] = None
    favorite_at: Optional[datetime] = None

    # updated_at favorite_at trashed_at 这些都是联动变化的, 不必再去检查, 但是数据更新时是从这里取的, 所以还是要加入
    __track_fields__ = [
        "deleted_at", "description", "is_trashed", "is_favorite", "updated_at", "favorite_at", "trashed_at"
    ]

    def __post_init__(self):
        # 初始化时只做数据清洗，不触发业务校验和 _mark_updated
        self.description = self.description.strip() if self.description else ""
        super().__post_init__()

    def _mark_updated(self):
        self.updated_at = now_utc()

    def validate_modifiable(self):
        if self.deleted_at is not None:
            raise PermissionError("Media has been deleted")
        if self.is_trashed:
            raise PermissionError("Media is in trash")

    def update_description(self, description: str):
        self.validate_modifiable()
        clean_desc = description.strip()
        if self.description == clean_desc:
            return
        if len(clean_desc) > 512:
            raise ValueError("Description too long")
        self.description = clean_desc
        self._mark_updated()

    def trash(self):
        if self.is_trashed or self.deleted_at:
            return
        self.is_trashed = True
        self.trashed_at = now_utc()
        self._mark_updated()

    def restore(self):
        if not self.is_trashed:
            return
        if self.deleted_at is not None:
            raise PermissionError("Cannot restore a deleted media")
        self.is_trashed = False
        self.trashed_at = None
        self._mark_updated()

    def delete(self):
        if self.deleted_at is not None:
            return
        self._mark_updated()
        self.deleted_at = now_utc()

    def favorite(self):
        self.validate_modifiable()
        if self.is_favorite:
            return
        self._mark_updated()
        self.is_favorite = True
        self.favorite_at = now_utc()

    def unfavorite(self):
        self.validate_modifiable()
        if not self.is_favorite:
            return
        self._mark_updated()
        self.is_favorite = False
        self.favorite_at = None

