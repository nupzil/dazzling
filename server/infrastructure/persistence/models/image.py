from datetime import datetime

from sqlalchemy import Column, BigInteger, String, Integer, func, FLOAT, DateTime
from sqlalchemy.orm import relationship

from infrastructure.persistence.helper.enum_type import EnumType
from shared.enums import ResolutionLevel
from infrastructure.persistence.database import Base
from domain.entities import ImageEntity


class Image(Base):
    __tablename__ = "images"

    id: int = Column(BigInteger, primary_key=True, comment="全局唯一ID")
    sha1: str = Column(String(64), unique=True, nullable=False, comment="SHA1")
    width: int = Column(Integer, nullable=False, comment="图片宽度")
    height: int = Column(Integer, nullable=False, comment="图片高度")
    file_size: int = Column(BigInteger, nullable=False, comment="文件大小（字节）")
    file_name: str = Column(String(256), default="", comment="文件名称")
    rel_path: str = Column(String(256), unique=True, nullable=False, comment="文件系统的相对路径")
    sharpness_score: float = Column(FLOAT, nullable=False, comment="清晰度打分-越高越好")
    mime_type: str = Column(String(64), nullable=False, comment="文件类型（MIME-TYPE）")
    extension: str = Column(String(64), nullable=False, comment="文件后缀（不一定正确，从原始文件名获取）")
    blur_hash: str = Column(String(256), nullable=False, comment="blurHash")
    resolution_level: ResolutionLevel = Column(EnumType(ResolutionLevel), nullable=False, comment="分辨率（HD、4k）")
    created_at: datetime = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")

    # 关系
    features = relationship("ImageFeature", uselist=False, back_populates="image")

    @classmethod
    def create(
        cls,
        *,
        id: int,
        sha1: str,
        rel_path: str,
        file_size: int,
        file_name: str,
        width: int,
        height: int,
        mime_type: str,
        extension: str,
        blur_hash: str,
        resolution_level: ResolutionLevel,
        sharpness_score: float,
    ) -> "Image":
        data = locals()
        data.pop("cls")
        return cls(**data)

    @staticmethod
    def from_entity(entity: ImageEntity) -> "Image":
        return Image(
            id=entity.id,
            sha1=entity.sha1,
            rel_path=entity.rel_path,
            file_size=entity.file_size,
            file_name=entity.file_name,
            width=entity.width,
            height=entity.height,
            mime_type=entity.mime_type,
            extension=entity.extension,
            blur_hash=entity.blur_hash,
            resolution_level=ResolutionLevel(entity.resolution_level.value),
            sharpness_score=entity.sharpness_score,
        )

    def to_entity(self) -> ImageEntity:
        return ImageEntity(
            id=self.id,
            sha1=self.sha1,
            rel_path=self.rel_path,
            width=self.width,
            height=self.height,
            extension=self.extension,
            blur_hash=self.blur_hash,
            file_size=self.file_size,
            file_name=self.file_name,
            mime_type=self.mime_type,
            created_at=self.created_at,
            sharpness_score=self.sharpness_score,
        )

    @staticmethod
    def to_entities(models: list["Image"]) -> list["ImageEntity"]:
        return [model.to_entity() for model in models]
