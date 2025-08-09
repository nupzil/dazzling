from datetime import datetime
from typing import Optional

from sqlalchemy import Column, BigInteger, func, String, Boolean, DateTime
from sqlalchemy.orm import relationship
from infrastructure.persistence.database import Base
from infrastructure.persistence.helper.enum_type import EnumType
from shared.enums import MediaType
from domain.entities import MediaEntity


class Media(Base):
    __tablename__ = "medias"

    id: int = Column(BigInteger, primary_key=True, comment="全局唯一ID")
    type: MediaType = Column(EnumType(MediaType), nullable=False, comment="媒体类型")
    content_id: int = Column(BigInteger, nullable=False, comment="具体媒体ID(图像ID/视频ID)")
    description: str = Column(String(512), default="", comment="媒体描述")

    is_trashed: bool = Column(Boolean, default=False, comment="是否被放入回收站")
    is_favorite: bool = Column(Boolean, default=False, comment="是否被收藏")

    created_at: datetime = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    updated_at: datetime = Column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), comment="更新时间"
    )
    trashed_at: Optional[datetime] = Column(DateTime(timezone=True), nullable=True, comment="放入回收站的时间")
    favorite_at: Optional[datetime] = Column(DateTime(timezone=True), nullable=True, comment="添加到收藏的时间")
    deleted_at: Optional[datetime] = Column(
        DateTime(timezone=True), nullable=True, comment="如果不为 Null 表示真正被删除了稍后会在定时任务处理"
    )

    # 关系
    tag_associations = relationship("MediaTagAssociation", back_populates="media", cascade="all, delete-orphan")
    group_associations = relationship("MediaGroupAssociation", back_populates="media", cascade="all, delete-orphan")

    tags = relationship("Tag", secondary="media_tags", viewonly=True)
    groups = relationship("Group", secondary="media_groups", viewonly=True)

    image = relationship("Image", primaryjoin="Media.content_id == foreign(Image.id)", uselist=False)
    video = relationship("Video", primaryjoin="Media.content_id == foreign(Video.id)", uselist=False)

    @classmethod
    def create(cls, *, id: int, type: MediaType, content_id: int) -> "Media":
        data = locals()
        data.pop("cls")
        return cls(**data)

    @staticmethod
    def from_entity(entity: MediaEntity) -> "Media":
        return Media(
            id=entity.id,
            type=entity.type.value,
            is_trashed=entity.is_trashed,
            is_favorite=entity.is_favorite,
            content_id=entity.content_id,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            trashed_at=entity.trashed_at,
            deleted_at=entity.deleted_at,
            favorite_at=entity.favorite_at,
            description=entity.description,
        )

    def to_entity(self) -> MediaEntity:
        return MediaEntity(
            id=self.id,
            type=self.type,
            is_trashed=self.is_trashed,
            is_favorite=self.is_favorite,
            content_id=self.content_id,
            created_at=self.created_at,
            updated_at=self.updated_at,
            description=self.description,
            trashed_at=self.trashed_at,
            favorite_at=self.favorite_at,
            deleted_at=self.deleted_at,
        )

    @staticmethod
    def to_entities(models: list["Media"]) -> list["MediaEntity"]:
        return [model.to_entity() for model in models]
