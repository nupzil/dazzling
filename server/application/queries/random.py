from typing import Optional
from dataclasses import dataclass

from application.contracts.common import ListResult
from core import register_query_handler, HandlerProtocol
from application.contracts.results import VideoMediaResult, ImageMediaResult
from application.services.random_media.random_media_service import RandomMediaService
from application.contracts.queries import (
    RandomImageMediaFileQuery,
    RandomVideoMediaFileQuery,
    RandomImageMediaQuery,
    RandomVideoMediaQuery,
)


@register_query_handler(RandomVideoMediaQuery)
@dataclass
class RandomVideoMediaQueryHandler(HandlerProtocol):
    random_media_service: RandomMediaService

    async def handle(self, query: RandomVideoMediaQuery) -> ListResult[VideoMediaResult]:
        return await self.random_media_service.get_random_video(limit=query.limit)


@register_query_handler(RandomVideoMediaFileQuery)
@dataclass
class RandomVideoMediaQueryHandler(HandlerProtocol):
    random_media_service: RandomMediaService

    async def handle(self, query: RandomVideoMediaFileQuery) -> Optional[VideoMediaResult]:
        result = await self.random_media_service.get_random_video(limit=1)
        return result.items[0] if result.items else None


@register_query_handler(RandomImageMediaQuery)
@dataclass
class RandomImageMediaListQueryHandler(HandlerProtocol):
    random_media_service: RandomMediaService

    async def handle(self, query: RandomImageMediaQuery) -> ListResult[ImageMediaResult]:
        return await self.random_media_service.get_random_image(limit=query.limit)


@register_query_handler(RandomImageMediaFileQuery)
@dataclass
class RandomImageMediaQueryHandler(HandlerProtocol):
    random_media_service: RandomMediaService

    async def handle(self, query: RandomImageMediaFileQuery) -> Optional[ImageMediaResult]:
        result = await self.random_media_service.get_random_image(limit=1)
        return result.items[0] if result.items else None
