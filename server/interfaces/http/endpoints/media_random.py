import httpx
from litestar import get, Controller
from litestar.response import Stream
from litestar.params import Parameter
from typing import Optional, AsyncGenerator, Annotated

from core import Dispatcher
from infrastructure.config import ConfigManager, Configure
from shared.exceptions import NotFoundError
from interfaces.http.responses import VideoMediaResponse, ImageMediaResponse, ListResponse
from application.contracts.queries import (
    RandomVideoMediaQuery,
    RandomVideoMediaFileQuery,
    RandomImageMediaFileQuery,
    RandomImageMediaQuery,
)


class MediaRandomController(Controller):
    path = "/random"
    tags = ["Random"]

    @get(
        "/images",
        summary="随机一批图片",
    )
    async def get_random_images(
        self,
        query_dispatcher: Dispatcher,
        limit: Annotated[int, Parameter(default=5, description="随机获取的图片数目")],
    ) -> ListResponse[ImageMediaResponse]:
        result = await query_dispatcher.dispatch(RandomImageMediaQuery(limit=limit))
        return ListResponse(
            total=result.total,
            items=[ImageMediaResponse.from_result(item) for item in result.items],
        )

    @get("/videos", summary="随机一批视频")
    async def get_random_videos(
        self,
        query_dispatcher: Dispatcher,
        limit: Annotated[int, Parameter(default=5, description="随机获取的视频数目")],
    ) -> ListResponse[VideoMediaResponse]:
        result = await query_dispatcher.dispatch(RandomVideoMediaQuery(limit=limit))
        return ListResponse(
            total=result.total,
            items=[VideoMediaResponse.from_result(item) for item in result.items],
        )

    @get("/image", summary="单张图片（文件流）")
    async def get_random_image_file(self, config: Configure, query_dispatcher: Dispatcher) -> Stream:
        media: Optional[ImageMediaResponse] = await query_dispatcher.dispatch(RandomImageMediaFileQuery())
        if not media:
            raise NotFoundError("没有可用的数据")

        # 转换为内部链接
        url = media.image.url.replace(config.assets_public_url, config.assets_inner_url)

        async def streamer() -> AsyncGenerator[bytes, None]:
            async with httpx.AsyncClient() as client:
                async with client.stream("GET", url) as response:
                    async for chunk in response.aiter_bytes():
                        yield chunk

        return Stream(streamer(), media_type=media.image.mime_type)

    @get("/video", summary="单个视频（文件流）")
    async def get_random_video_file(self, config: Configure, query_dispatcher: Dispatcher) -> Stream:
        media: Optional[VideoMediaResponse] = await query_dispatcher.dispatch(RandomVideoMediaFileQuery())
        if not media:
            raise NotFoundError("没有可用的数据")

        # 转换为内部链接
        url = media.video.url.replace(config.assets_public_url, config.assets_inner_url)

        async def streamer() -> AsyncGenerator[bytes, None]:
            async with httpx.AsyncClient() as client:
                async with client.stream("GET", url) as response:
                    async for chunk in response.aiter_bytes():
                        yield chunk

        return Stream(streamer(), media_type=media.video.mime_type)
