from datetime import datetime
from typing import Optional

from sqlalchemy import Column, BigInteger, func, String, Boolean, DateTime, Index, text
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
    description: str = Column(String(512), server_default="", comment="媒体描述")
    file_size: int = Column(BigInteger, nullable=False, comment="文件大小, 方便查询冗余字段")

    is_trashed: bool = Column(Boolean, default=False, nullable=False, server_default=text("FALSE"), comment="是否被放入回收站")
    is_favorite: bool = Column(Boolean, default=False, nullable=False, server_default=text("FALSE"), comment="是否被收藏")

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

    __table_args__ = (
        # 1. 默认排序索引 (Scene.DEFAULT)
        Index(
            "idx_media_default_sort",
            "created_at", "id",
            postgresql_where=(deleted_at == None) & (is_trashed == False)
        ),
        # 2. 收藏夹部分索引 (Scene.FAVORITE)
        Index(
            "idx_media_favorite_sort",
            "favorite_at",
            postgresql_where=(deleted_at == None) & (is_trashed == False) & (is_favorite == True)
        ),
        # 3. 回收站部分索引 (Scene.TRASH)
        Index(
            "idx_media_trash_sort",
            "trashed_at",
            postgresql_where=(deleted_at == None) & (is_trashed == True)
        ),
        # 4. 文件大小索引
        Index(
            "idx_media_size_sort",
            "file_size",
            postgresql_where=(deleted_at == None) & (is_trashed == False)
        ),
    )

    @classmethod
    def create(cls, *, id: int, type: MediaType, content_id: int, file_size: int) -> "Media":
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
            file_size=entity.file_size,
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
            file_size=self.file_size,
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
