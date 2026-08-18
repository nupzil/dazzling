from datetime import datetime
from typing import Optional

from pydantic import Field

from application.contracts.results import GroupStatsResult
from interfaces.http.responses.base import BaseResponse


class GroupStatsResponse(BaseResponse):
    id: str = Field(..., description="自增ID")
    name: str = Field(..., description="分组名称")
    cover_url: Optional[str] = Field(..., description="相册封面")
    description: str = Field(..., description="分组描述")
    created_at: datetime = Field(..., description="创建时间")

    image_count: int = Field(..., description="包含的图片数目")
    video_count: int = Field(..., description="包含的视频数目")

    @staticmethod
    def from_result(result: "GroupStatsResult") -> "GroupStatsResponse":
        response = GroupStatsResponse(
            id=result.id,
            name=result.name,
            cover_url=result.cover_url,
            description=result.description,
            created_at=result.created_at,
            image_count=result.image_count,
            video_count=result.video_count,
        )
        return response
