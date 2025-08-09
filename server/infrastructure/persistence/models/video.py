from datetime import datetime

from sqlalchemy import Column, BigInteger, func, String, Integer, Float, DateTime
from sqlalchemy.orm import relationship

from infrastructure.persistence.helper.enum_type import EnumType
from shared.enums import ResolutionLevel
from infrastructure.persistence.database import Base
from domain.entities import VideoEntity


class Video(Base):
    __tablename__ = "videos"

    id: int = Column(BigInteger, primary_key=True, comment="全局唯一ID")
    sha1: str = Column(String(64), unique=True, nullable=False, comment="SHA1")
    rel_path: str = Column(String(256), unique=True, nullable=False, comment="文件存储的相对路径")
    width: int = Column(Integer, nullable=False, comment="视频宽度")
    height: int = Column(Integer, nullable=False, comment="视频高度")
    duration: float = Column(Float, nullable=False, comment="视频持续时间")
    file_size: int = Column(BigInteger, nullable=False, comment="文件大小（字节）")
    file_name: str = Column(String(256), default="", comment="文件名称")
    mime_type: str = Column(String(64), nullable=False, comment="文件类型（MIME-TYPE）")
    extension: str = Column(String(64), nullable=False, comment="文件后缀（不一定正确，从原始文件名获取）")
    blur_hash: str = Column(String(256), nullable=False, comment="封面图的 blurHash")
    cover_object: str = Column(String(256), unique=True, nullable=False, comment="存储于对象存储中的封面图ID")

    frame_rate: float = Column(Float, nullable=False, comment="帧率")
    bitrate: int = Column(Integer, nullable=False, comment="比特率（kbps）")
    container_format: str = Column(String(128), nullable=False, comment="视频格式")
    codec: str = Column(String(64), nullable=False, comment="视频编码（如 H.264）")
    frame_count: int = Column(Integer, nullable=False, comment="帧数（可用于质量判断）")
    sharpness_score: float = Column(Float, default=0.0, comment="视频清晰度评分（从内容关键帧估算）")
    resolution_level: ResolutionLevel = Column(EnumType(ResolutionLevel), nullable=False, comment="分辨率（HD、4k）")

    created_at: datetime = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")

    # 关系
    features = relationship("VideoFeature", uselist=False, back_populates="video")
    frame_features = relationship("VideoFrameFeature", uselist=False, back_populates="video")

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
        duration: float,
        mime_type: str,
        extension: str,
        blur_hash: str,
        cover_object: str,
        codec: str,
        bitrate: int,
        frame_count: int,
        frame_rate: float,
        container_format: str,
        sharpness_score: float,
        resolution_level: ResolutionLevel,
    ) -> "Video":
        data = locals()
        data.pop("cls")
        return cls(**data)

    @staticmethod
    def from_entity(entity: VideoEntity) -> "Video":
        return Video(
            id=entity.id,
            sha1=entity.sha1,
            file_size=entity.file_size,
            file_name=entity.file_name,
            width=entity.width,
            height=entity.height,
            duration=entity.duration,
            mime_type=entity.mime_type,
            extension=entity.extension,
            blur_hash=entity.blur_hash,
            rel_path=entity.rel_path,
            cover_object=entity.cover_object,
            frame_rate=entity.frame_rate,
            bitrate=entity.bitrate,
            container_format=entity.container_format,
            codec=entity.codec,
            frame_count=entity.frame_count,
            sharpness_score=entity.sharpness_score,
            resolution_level=ResolutionLevel(entity.resolution_level.value),
        )

    def to_entity(self) -> VideoEntity:
        return VideoEntity(
            id=self.id,
            sha1=self.sha1,
            file_size=self.file_size,
            file_name=self.file_name,
            width=self.width,
            height=self.height,
            duration=self.duration,
            mime_type=self.mime_type,
            extension=self.extension,
            blur_hash=self.blur_hash,
            rel_path=self.rel_path,
            cover_object=self.cover_object,
            frame_rate=self.frame_rate,
            bitrate=self.bitrate,
            container_format=self.container_format,
            codec=self.codec,
            frame_count=self.frame_count,
            sharpness_score=self.sharpness_score,
            created_at=self.created_at,
        )

    @staticmethod
    def to_entities(models: list["Video"]) -> list["VideoEntity"]:
        return [model.to_entity() for model in models]
