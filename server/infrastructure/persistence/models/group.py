from datetime import datetime
from typing import Optional

from sqlalchemy import Column, BigInteger, String, func, Integer, DateTime, Boolean, false
from sqlalchemy.orm import relationship
from infrastructure.persistence.database import Base
from domain.entities.group import GroupEntity
from sqlalchemy.ext.associationproxy import association_proxy


class Group(Base):
    __tablename__ = "groups"

    id: int = Column(BigInteger, primary_key=True, autoincrement=True, comment="自增主键")
    name: str = Column(String(256), unique=True, nullable=False, comment="分组名称")
    description: str = Column(String(512), nullable=False, server_default="", comment="分组描述")
    position: int = Column(Integer, nullable=False, server_default="0", comment="排序顺序数字")
    cover_id: Optional[int] = Column(BigInteger, nullable=True, comment="封面的媒体 ID（可能是图片或视频）")
    is_cover_manual: bool = Column(Boolean, default=False, nullable=False, server_default=false(), comment="是否手动设置了封面")
    created_at: datetime = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    updated_at: datetime = Column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), comment="更新时间"
    )

    # 关系
    media_associations = relationship("MediaGroupAssociation", back_populates="group", cascade="all, delete-orphan")
    media_items = association_proxy("media_associations", "media")

    @classmethod
    def create(cls, *, name: str, description: str, position: int, cover_id: Optional[int] = None, is_cover_manual: Optional[bool]) -> "Group":
        data = locals()
        data.pop("cls")
        return cls(**data)

    @staticmethod
    def from_entity(entity: GroupEntity) -> "Group":
        return Group(
            id=entity.id,
            name=entity.name,
            description=entity.description,
            position=entity.position,
            cover_id=entity.cover_id,
            is_cover_manual=entity.is_cover_manual,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )

    def to_entity(self) -> GroupEntity:
        return GroupEntity(
            id=self.id,
            name=self.name,
            description=self.description,
            position=self.position,
            cover_id=self.cover_id,
            created_at=self.created_at,
            is_cover_manual=self.is_cover_manual,
            updated_at=self.updated_at,
        )

    @staticmethod
    def to_entities(models: list["Group"]) -> list["GroupEntity"]:
        return [model.to_entity() for model in models]
