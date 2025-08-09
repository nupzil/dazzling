from dataclasses import dataclass

from sqlalchemy import select
from typing import AsyncGenerator, List
from sqlalchemy.ext.asyncio import AsyncSession
from infrastructure.persistence.models import Image, ImageFeature, Media


@dataclass
class ImageFeatureResult:
    phash: str
    media_id: int
    vgg_vec: List[float]
    resnet_vec: List[float]


class ImageRepository:

    @staticmethod
    async def stream_query_image_features(session: AsyncSession) -> AsyncGenerator[ImageFeature, None]:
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
            yield ImageFeatureResult(
                phash=row["phash"], vgg_vec=row["vgg_vec"], media_id=row["media_id"], resnet_vec=row["resnet_vec"]
            )
