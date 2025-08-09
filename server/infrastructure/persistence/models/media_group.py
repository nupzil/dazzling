from datetime import datetime

from sqlalchemy import Column, BigInteger, ForeignKey, func, Integer, PrimaryKeyConstraint, DateTime
from sqlalchemy.orm import relationship
from infrastructure.persistence.database import Base


class MediaGroupAssociation(Base):
    __tablename__ = "media_groups"

    group_id: int = Column(BigInteger, ForeignKey("groups.id", ondelete="CASCADE"), nullable=False, comment="分组ID")
    media_id: int = Column(BigInteger, ForeignKey("medias.id", ondelete="CASCADE"), nullable=False, comment="媒体ID")
    position: int = Column(Integer, nullable=False, default=0, server_default="0", comment="组内排序")
    created_at: datetime = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")

    __table_args__ = (PrimaryKeyConstraint("media_id", "group_id", name="media_group_pk"),)

    # 关系
    group = relationship("Group", back_populates="media_associations")
    media = relationship("Media", back_populates="group_associations")

    def update_position(self, new_position):
        self.position = new_position

    @classmethod
    def create(cls, *, media_id: int, group_id: int, position: int) -> "MediaGroupAssociation":
        data = locals()
        data.pop("cls")
        return cls(**data)
