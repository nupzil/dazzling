from datetime import datetime

from sqlalchemy import Column, BigInteger, String, func, DateTime
from sqlalchemy.orm import relationship
from infrastructure.persistence.database import Base
from domain.entities import TagEntity
from sqlalchemy.ext.associationproxy import association_proxy


class Tag(Base):
    __tablename__ = "tags"

    id: int = Column(BigInteger, primary_key=True, autoincrement=True, comment="自增主键")
    name: str = Column(String(256), unique=True, nullable=False, comment="标签名称")
    created_at: datetime = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")

    # 关系
    media_associations = relationship("MediaTagAssociation", back_populates="tag", cascade="all, delete-orphan")
    media_items = association_proxy("media_associations", "media")

    @classmethod
    def create(cls, *, id: int, name: str) -> "Tag":
        data = locals()
        data.pop("cls")
        return cls(**data)

    @staticmethod
    def from_entity(entity: TagEntity) -> "Tag":
        return Tag(
            id=entity.id,
            name=entity.name,
            created_at=entity.created_at,
        )

    def to_entity(self) -> TagEntity:
        return TagEntity(
            id=self.id,
            name=self.name,
            created_at=self.created_at,
        )

    @staticmethod
    def to_entities(models: list["Tag"]) -> list["TagEntity"]:
        return [model.to_entity() for model in models]
