from datetime import datetime
from sqlalchemy.orm import relationship
from sqlalchemy import Column, BigInteger, ForeignKey, ARRAY, Float, func, String, Integer, DateTime

from infrastructure.persistence.database import Base


class ImageFeature(Base):
    __tablename__ = "image_features"

    id: int = Column(BigInteger, primary_key=True, autoincrement=True, comment="自增主键")
    image_id: int = Column(BigInteger, ForeignKey("images.id", ondelete="CASCADE"), unique=True, nullable=False)
    phash: str = Column(String(256), nullable=False, comment="256位感知哈希")
    dhash: str = Column(String(256), nullable=False, comment="256位差异哈希")
    ahash: str = Column(String(256), nullable=False, comment="256位平均哈希")
    vgg_dim: int = Column(Integer, nullable=False, comment="VGG 特征维度")
    vgg_vec: list[float] = Column(ARRAY(Float), nullable=False, comment="VGG 特征")
    resnet_dim: int = Column(Integer, nullable=False, comment="resNet 特征维度")
    resnet_vec: list[float] = Column(ARRAY(Float), nullable=False, comment="resNet 特征")
    created_at: datetime = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")

    # 关系
    image = relationship("Image", back_populates="features")

    @classmethod
    def create(
        cls,
        *,
        image_id: int,
        phash: str,
        dhash: str,
        ahash: str,
        vgg_dim: int,
        vgg_vec: list[float],
        resnet_dim: int,
        resnet_vec: list[float],
    ) -> "ImageFeature":
        data = locals()
        data.pop("cls")
        return cls(**data)
