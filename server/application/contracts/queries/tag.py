from pydantic import BaseModel, Field


class TagQuery(BaseModel):
    pass


class MediaTagQuery(BaseModel):
    media_id: int = Field(..., description="媒体 ID")


class MediaStatsQuery(BaseModel):
    pass
