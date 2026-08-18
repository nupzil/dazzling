from dataclasses import dataclass

from sqlalchemy import select
from typing import AsyncGenerator, List
from sqlalchemy.ext.asyncio import AsyncSession

from domain.repositories.media_feature_repo import IMediaFeatureRepository
from infrastructure.persistence.models import Image, ImageFeature, Media, Video, VideoFeature


@dataclass
class MediaFeatureResult:
    phash: str
    media_id: int
    vgg_vec: List[float]
    resnet_vec: List[float]


class MediaFeatureRepository(IMediaFeatureRepository):

    async def stream_image_features(self, session: AsyncSession) -> AsyncGenerator[ImageFeature, None]:
        result = await session.stream(
            select(
                ImageFeature.phash,
                ImageFeature.vgg_vec,
                ImageFeature.resnet_vec,
                Media.id.label("media_id"),
            )
            .select_from(ImageFeature)
            .join(Image, Image.id == ImageFeature.image_id)
            .join(Media, Media.content_id == Image.id)
            .execution_options(stream_results=True)
        )
        async for row in result.mappings():
            yield MediaFeatureResult(
                phash=row["phash"], vgg_vec=row["vgg_vec"], media_id=row["media_id"], resnet_vec=row["resnet_vec"]
            )

    async def stream_video_features(self,session: AsyncSession) -> AsyncGenerator[VideoFeature, None]:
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
            yield MediaFeatureResult(
                phash=row["phash"], vgg_vec=row["vgg_vector"], media_id=row["media_id"], resnet_vec=row["resnet_vector"]
            )
