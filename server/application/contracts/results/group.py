from pydantic import Field, BaseModel
from typing import Optional
from datetime import datetime

from infrastructure.persistence.models import Group


class GroupResult(BaseModel):
    id: int = Field(..., description="自增ID")
    name: str = Field(..., description="分组名称")
    position: int = Field(..., description="排序顺序数字")
    cover_id: Optional[int] = Field(..., description="封面的媒体 ID（可能是图片或视频）")
    description: str = Field(..., description="分组描述")
    created_at: datetime = Field(..., description="创建时间")
    updated_at: datetime = Field(..., description="更新时间")

    @staticmethod
    def from_model(model: Group) -> "GroupResult":
        return GroupResult(
            id=model.id,
            name=model.name,
            position=model.position,
            cover_id=model.cover_id,
            description=model.description,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )


class GroupStatsResult(BaseModel):
    id: int = Field(..., description="自增ID")
    name: str = Field(..., description="分组名称")
    position: int = Field(..., description="分组排序字段")
    cover_id: Optional[int] = Field(..., description="相册封面ID")
    cover_url: Optional[str] = Field(..., description="相册封面图片")
    description: str = Field(..., description="分组描述")
    created_at: datetime = Field(..., description="创建时间")
    updated_at: datetime = Field(..., description="更新时间")

    image_count: int = Field(..., description="包含的图片数目")
    video_count: int = Field(..., description="包含的视频数目")
