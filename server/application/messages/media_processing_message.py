import uuid
from typing import Optional
from datetime import datetime, timezone
from dataclasses import dataclass, field
from shared.enums import ImportSourceType
from shared.utils.timezone import now_utc


@dataclass
class MediaProcessingMessage:
    id: uuid.UUID
    batch_id: int
    source_type: ImportSourceType
    file_path: Optional[str] = None  # 本地文件路径（DIR 源直接给，OSS 需要下载后填）
    object_name: Optional[str] = None  # OSS 的 object name（用于下载或检查是否已下载）
    created_at: datetime = field(default_factory=now_utc)

    @property
    def download_key(self) -> str:
        if self.source_type == ImportSourceType.DIR:
            return self.file_path
        return self.object_name

    def to_dict(self) -> dict:
        return {
            "id": str(self.id),
            "batch_id": self.batch_id,
            "file_path": self.file_path,
            "object_name": self.object_name,
            "source_type": self.source_type.value,
            "created_at": self.created_at.isoformat(),
        }

    @classmethod
    def from_dict(cls, data: dict) -> "MediaProcessingMessage":
        return cls(
            id=uuid.UUID(data["id"]),
            batch_id=int(data["batch_id"]),
            file_path=data.get("file_path"),
            object_name=data.get("object_name"),
            source_type=ImportSourceType(data["source_type"]),
            created_at=datetime.fromisoformat(data["created_at"]),
        )

    @staticmethod
    def create_import_task(*, batch_id: int, file_path: str) -> "MediaProcessingMessage":
        return MediaProcessingMessage(
            id=uuid.uuid4(),
            batch_id=batch_id,
            file_path=file_path,
            source_type=ImportSourceType.DIR,
        )

    @staticmethod
    def create_upload_task(*, batch_id: int, object_name: str) -> "MediaProcessingMessage":
        return MediaProcessingMessage(
            id=uuid.uuid4(),
            batch_id=batch_id,
            object_name=object_name,
            source_type=ImportSourceType.OSS,
        )
