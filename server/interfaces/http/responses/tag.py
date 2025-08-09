from datetime import datetime

from pydantic import Field

from application.contracts.results import TagStatsResult
from interfaces.http.responses.base import BaseResponse


class TagStatsResponse(BaseResponse):
    id: str = Field(..., description="自增ID")
    name: str = Field(..., description="标签名称")
    created_at: datetime = Field(..., description="创建时间")

    image_count: int = Field(..., description="包含的图片数目")
    video_count: int = Field(..., description="包含的视频数目")

    @staticmethod
    def from_result(result: "TagStatsResult") -> "TagStatsResponse":
        response = TagStatsResponse(
            id=result.id,
            name=result.name,
            created_at=result.created_at,
            image_count=result.image_count,
            video_count=result.video_count,
        )
        return response
