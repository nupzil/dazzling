from dataclasses import dataclass

from sqlalchemy import select
from typing import AsyncGenerator, List
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.persistence.models import Video, VideoFeature, Media


@dataclass
class VideoFeatureResult:
    phash: str
    media_id: int
    vgg_vec: List[float]
    resnet_vec: List[float]


class VideoRepository:

    # 从数据库流式加载所有的视频特征数据
    @staticmethod
    async def stream_query_video_features(session: AsyncSession) -> AsyncGenerator[VideoFeature, None]:
        result = await session.stream(
            select(
                VideoFeature.phash,
                VideoFeature.vgg_vector,
                VideoFeature.resnet_vector,
                Media.id.label("media_id"),
            )
            .select_from(VideoFeature)
            .join(Video, Video.id == VideoFeature.video_id)
            .join(Media, Media.content_id == Video.id)
            .execution_options(stream_results=True)
        )
        async for row in result.mappings():
            yield VideoFeatureResult(
                phash=row["phash"], vgg_vec=row["vgg_vector"], media_id=row["media_id"], resnet_vec=row["resnet_vector"]
            )
