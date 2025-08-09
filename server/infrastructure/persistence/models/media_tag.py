from datetime import datetime

from sqlalchemy import Column, BigInteger, PrimaryKeyConstraint, ForeignKey, func, DateTime
from sqlalchemy.orm import relationship
from infrastructure.persistence.database import Base


class MediaTagAssociation(Base):
    __tablename__ = "media_tags"

    tag_id: int = Column(BigInteger, ForeignKey("tags.id", ondelete="CASCADE"), nullable=False, comment="标签ID")
    media_id: int = Column(BigInteger, ForeignKey("medias.id", ondelete="CASCADE"), nullable=False, comment="媒体ID")
    created_at: datetime = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")

    __table_args__ = (PrimaryKeyConstraint("media_id", "tag_id", name="media_tag_pk"),)

    # 关系
    tag = relationship("Tag", back_populates="media_associations")
    media = relationship("Media", back_populates="tag_associations")

    @classmethod
    def create(cls, tag_id: int, media_id: int):
        return cls(tag_id=tag_id, media_id=media_id)
