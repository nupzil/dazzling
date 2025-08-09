from datetime import datetime

from sqlalchemy import Column, BigInteger, func, ForeignKey, String, Integer, DateTime, Float, ARRAY
from sqlalchemy import UniqueConstraint
from sqlalchemy.orm import relationship
from infrastructure.persistence.database import Base


class VideoFeature(Base):
    __tablename__ = "video_features"

    id: int = Column(BigInteger, primary_key=True, autoincrement=True, comment="自增主键")
    video_id: int = Column(BigInteger, ForeignKey("videos.id", ondelete="CASCADE"), nullable=False, comment="视频ID")

    vgg_dim: int = Column(Integer, nullable=False, comment="vgg 特征维度")
    resnet_dim: int = Column(Integer, nullable=False, comment="resNet 特征维度")
    phash: str = Column(String(256), nullable=False, comment="256位感知哈希（关键帧融合的）")
    vgg_vector: list[float] = Column(ARRAY(Float), nullable=False, comment="关键帧融合 vgg 特征")
    resnet_vector: list[float] = Column(ARRAY(Float), nullable=False, comment="关键帧融合 resNet 特征")
    fusion_method: str = Column(String(64), nullable=False, comment="关键帧特征的融合算法")

    updated_at: datetime = Column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), comment="更新时间"
    )
    created_at: datetime = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")

    # 关系
    video = relationship("Video", back_populates="features")

    @classmethod
    def create(
        cls,
        *,
        video_id: int,
        vgg_dim: int,
        phash: str,
        resnet_dim: int,
        vgg_vector: list[float],
        resnet_vector: list[float],
        fusion_method: str,
    ) -> "VideoFeature":
        data = locals()
        data.pop("cls")
        return cls(**data)


class VideoFrameFeature(Base):
    """
    每个视频提取一组关键帧，对每个关键帧使用 vgg 提取特征，再融合成一个向量特征，放入 faiss 中进行检索
    使用 PySceneDetect.content 提取内容关键帧
    """

    __tablename__ = "video_frame_features"
    id: int = Column(BigInteger, primary_key=True, autoincrement=True, comment="自增主键")
    video_id: int = Column(BigInteger, ForeignKey("videos.id", ondelete="CASCADE"), nullable=False, comment="视频ID")

    index: int = Column(Integer, nullable=False, comment="关键帧帧号")
    phash: str = Column(String(256), nullable=False, comment="256位感知哈希")
    vgg_dim: int = Column(Integer, nullable=False, comment="VGG 特征维度")
    vgg_vec: list[float] = Column(ARRAY(Float), nullable=False, comment="VGG 特征")
    resnet_dim: int = Column(Integer, nullable=False, comment="resNet 特征维度")
    resnet_vec: list[float] = Column(ARRAY(Float), nullable=False, comment="resNet 特征")

    sharpness: float = Column(Float, nullable=False, comment="清晰度打分")
    timestamp: float = Column(Float, nullable=False, comment="关键帧对应视频时间点（秒）")
    created_at: datetime = Column(DateTime(timezone=True), server_default=func.now(), comment="关键帧提取时间")

    __table_args__ = (UniqueConstraint("video_id", "index", name="uix_video_frame_index"),)

    # 关系
    video = relationship("Video", back_populates="frame_features")

    @classmethod
    def create(
        cls,
        *,
        video_id: int,
        index: int,
        phash: str,
        vgg_dim: int,
        resnet_dim: int,
        sharpness: float,
        vgg_vec: list[float],
        resnet_vec: list[float],
        timestamp: float,
    ) -> "VideoFrameFeature":
        data = locals()
        data.pop("cls")
        return cls(**data)
