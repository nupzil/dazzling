from datetime import datetime

from pydantic import Field, BaseModel

from infrastructure.persistence.models import Tag


class TagResult(BaseModel):
    id: int = Field(..., description="自增ID")
    name: str = Field(..., description="标签名称")
    created_at: datetime = Field(..., description="创建时间")

    @staticmethod
    def from_model(entity: Tag) -> "TagResult":
        return TagResult(
            id=entity.id,
            name=entity.name,
            created_at=entity.created_at,
        )


class TagStatsResult(BaseModel):
    id: int = Field(..., description="自增ID")
    name: str = Field(..., description="标签名称")
    created_at: datetime = Field(..., description="创建时间")
    image_count: int = Field(..., description="包含的图片数目")
    video_count: int = Field(..., description="包含的视频数目")
