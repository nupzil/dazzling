from typing import Annotated
from litestar.params import Parameter
from litestar import get, MediaType as ResponseMediaType, Controller
from litestar.contrib.jinja import JinjaTemplateEngine

import shared.enums
from application.contracts.common import Pager, PaginatedResult
from application.contracts.queries.core import MediaDetailQuery
from application.contracts.queries.media import SimilarityMediaClusterQuery, SimilarityClustersQuery
from application.contracts.results import MediaResult, MediaCluster, MediaListResult
from core import Dispatcher
from infrastructure.config import Configure
from interfaces.http.responses.base import PaginatedResponse
from interfaces.http.responses.resoures import SimilarityVideoResponse, MediaClusterResponse
from shared.enums import SimilarMethod, MediaType
from core.version import API_PREFIX
from application.contracts.queries import VideoSimilarityQuery, ImageSimilarityQuery
from interfaces.http.responses import SimilarityImageResponse, ListResponse, MediaListResponse

template_engine = JinjaTemplateEngine(directory="templates")


class MediaSimilarityController(Controller):
    tags = ["Similarity"]
    path = "/media-similarity"

    @get("/images", summary="查询与某张图片相似的图片")
    async def get_similar_images(
        self,
        query_dispatcher: Dispatcher,
        media_id: Annotated[str, Parameter(query="id", description="图片的媒体 ID")],
        method: Annotated[SimilarMethod, Parameter(default=SimilarMethod.vgg, description="查找算法")],
        limit: Annotated[int, Parameter(query="topK", default=10, le=101, ge=10, description="最相似的前 K 个")],
    ) -> ListResponse[SimilarityImageResponse]:
        result = await query_dispatcher.dispatch(ImageSimilarityQuery(media_id=media_id, method=method, limit=limit))
        return ListResponse(
            total=result.total,
            items=[SimilarityImageResponse.from_result(item) for item in result.items],
        )

    @get("/images/cluster", summary="查询相似图片集合")
    async def get_similar_image_clusters(
        self,
        pager: Pager,
        query_dispatcher: Dispatcher,
        method: Annotated[SimilarMethod, Parameter(default=SimilarMethod.vgg, description="查找算法")],
    ) -> PaginatedResponse[MediaClusterResponse]:
        result: PaginatedResult[MediaCluster] = await query_dispatcher.dispatch(
            SimilarityClustersQuery(method=method, pager=pager, type=shared.enums.MediaType.IMAGE)
        )
        return PaginatedResponse(
            total_items=result.total_items,
            page=result.page,
            page_size=result.page_size,
            items=[MediaClusterResponse.from_result(item) for item in result.items],
        )

    @get("/cluster/{cluster_id:int}", summary="查询指定的相似媒体集合")
    async def get_similar_image_cluster_by_id(
        self,
        pager: Pager,
        cluster_id: int,
        query_dispatcher: Dispatcher,
    ) -> MediaListResponse:
        result: MediaListResult = await query_dispatcher.dispatch(
            SimilarityMediaClusterQuery(cluster_id=cluster_id, pager=pager)
        )
        return MediaListResponse.from_result(result)

    @get("/videos", summary="查询与某视频相似的视频")
    async def get_similar_videos(
        self,
        query_dispatcher: Dispatcher,
        media_id: Annotated[str, Parameter(query="id", description="视频的媒体 ID")],
        method: Annotated[SimilarMethod, Parameter(default=SimilarMethod.vgg, description="查找算法")],
        limit: Annotated[int, Parameter(query="topK", default=10, le=101, ge=10, description="最相似的前 K 个")],
    ) -> ListResponse[SimilarityVideoResponse]:
        result = await query_dispatcher.dispatch(VideoSimilarityQuery(media_id=media_id, method=method, limit=limit))
        return ListResponse(
            total=result.total,
            items=[SimilarityVideoResponse.from_result(item) for item in result.items],
        )

    @get("/videos/cluster", summary="查询相似视频集合")
    async def get_similar_video_clusters(
        self,
        pager: Pager,
        query_dispatcher: Dispatcher,
        method: Annotated[SimilarMethod, Parameter(default=SimilarMethod.vgg, description="查找算法")],
    ) -> PaginatedResponse[MediaClusterResponse]:
        result: PaginatedResult[MediaCluster] = await query_dispatcher.dispatch(
            SimilarityClustersQuery(method=method, pager=pager, type=shared.enums.MediaType.VIDEO)
        )
        return PaginatedResponse(
            total_items=result.total_items,
            page=result.page,
            page_size=result.page_size,
            items=[MediaClusterResponse.from_result(item) for item in result.items],
        )

    @get("/medias", summary="查询与相似的媒体")
    async def get_similar_medias(
        self,
        query_dispatcher: Dispatcher,
        media_id: Annotated[str, Parameter(query="id", description="媒体 ID")],
        method: Annotated[SimilarMethod, Parameter(default=SimilarMethod.vgg, description="查找算法")],
        limit: Annotated[int, Parameter(query="topK", default=10, le=101, ge=10, description="最相似的前 K 个")],
    ) -> ListResponse[SimilarityVideoResponse] | ListResponse[SimilarityImageResponse]:
        media: MediaResult = await query_dispatcher.dispatch(MediaDetailQuery(media_id=media_id))
        if media.type == MediaType.IMAGE:
            result = await query_dispatcher.dispatch(
                ImageSimilarityQuery(media_id=media_id, method=method, limit=limit)
            )
            return ListResponse(
                total=result.total,
                items=[SimilarityImageResponse.from_result(item) for item in result.items],
            )
        elif media.type == MediaType.VIDEO:
            result = await query_dispatcher.dispatch(
                VideoSimilarityQuery(media_id=media_id, method=method, limit=limit)
            )
            return ListResponse(
                total=result.total,
                items=[SimilarityVideoResponse.from_result(item) for item in result.items],
            )
        else:
            raise NotImplementedError

    @get("/images/page", summary="相似图片 HTML 预览页", media_type=ResponseMediaType.HTML)
    async def render_similar_images_page(
        self,
        config: Configure,
        media_id: Annotated[str, Parameter(query="id", description="图片的媒体 ID")],
        method: Annotated[SimilarMethod, Parameter(default=SimilarMethod.vgg, description="查找算法")],
        limit: Annotated[int, Parameter(query="topK", default=10, le=101, ge=10, description="最相似的前 K 个")],
    ) -> str:
        return template_engine.get_template("similarity_viewer.html").render(
            limit=limit,
            method=method.value,
            media_id=media_id,
            prefix=f"{config.server_public_url}{API_PREFIX}",
        )

    @get("/images/page2", summary="相似图片 HTML 预览页", media_type=ResponseMediaType.HTML)
    async def render_similar_images_page2(
        self,
        config: Configure,
        media_id: Annotated[str, Parameter(query="id", description="图片的媒体 ID")],
        method: Annotated[SimilarMethod, Parameter(default=SimilarMethod.vgg, description="查找算法")],
        limit: Annotated[int, Parameter(query="topK", default=10, le=101, ge=10, description="最相似的前 K 个")],
    ) -> str:
        return template_engine.get_template("similarity_viewer2.html").render(
            limit=limit,
            method=method.value,
            media_id=media_id,
            prefix=f"{config.server_public_url}{API_PREFIX}",
        )
