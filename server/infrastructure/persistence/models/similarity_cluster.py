from datetime import datetime

from sqlalchemy import Column, BigInteger, String, func, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from infrastructure.persistence.database import Base
from shared.enums import MediaType
from infrastructure.persistence.helper.enum_type import EnumType


class SimilarityCluster(Base):
    __tablename__ = "similarity_clusters"

    id: int = Column(BigInteger, primary_key=True, autoincrement=True)
    type: MediaType = Column(EnumType(MediaType), nullable=False, comment="媒体类型")
    algo: str = Column(String(64), nullable=False, comment="算法：phash、vgg、resnet等")
    created_at: datetime = Column(DateTime(timezone=True), server_default=func.now())

    # 关系
    media = relationship("SimilarityClusterMember", back_populates="cluster", cascade="all, delete-orphan")

    @classmethod
    def create(cls, *, type: MediaType, algo: str) -> "SimilarityCluster":
        data = locals()
        data.pop("cls")
        return cls(**data)


class SimilarityClusterMember(Base):
    __tablename__ = "similarity_cluster_members"

    id: int = Column(BigInteger, primary_key=True, autoincrement=True)
    media_id: int = Column(BigInteger, nullable=False)
    cluster_id: int = Column(BigInteger, ForeignKey("similarity_clusters.id", ondelete="CASCADE"), nullable=False)

    # 关系
    cluster = relationship("SimilarityCluster", back_populates="media")

    @classmethod
    def create(cls, *, cluster_id: int, media_id: int) -> "SimilarityCluster":
        data = locals()
        data.pop("cls")
        return cls(**data)
