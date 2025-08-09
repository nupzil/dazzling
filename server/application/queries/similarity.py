from dataclasses import dataclass
from typing import Optional, Tuple, Dict, List

from sqlalchemy import select, func

from application.assembler import MediaResponseAssembler
from application.contracts.common import ListResult, PaginatedResult
from application.contracts.queries import ImageSimilarityQuery, VideoSimilarityQuery
from application.contracts.queries.media import SimilarityMediaClusterQuery, SimilarityClustersQuery
from application.contracts.results import SimilarityImageResult, MediaResult, MediaCluster
from application.contracts.results.wapper import SimilarityVideoResult
from application.queries.base.base_media_query import BaseMediaQueryService
from core import register_query_handler, HandlerProtocol
from infrastructure.media.similarity_engine import SimilarityService
from infrastructure.persistence.models import (
    ImageFeature,
    Image,
    Media,
    VideoFeature,
    Video,
    SimilarityCluster,
    SimilarityClusterMember,
)
from infrastructure.persistence.unit_of_work import UnitOfWorkFactory
from shared.enums import MediaType, SimilarMethod
from shared.exceptions import NotFoundError


@register_query_handler(ImageSimilarityQuery)
@dataclass
class SimilarImagesQueryHandler(BaseMediaQueryService, HandlerProtocol):
    similarity_service: SimilarityService
    unit_of_work_factory: UnitOfWorkFactory
    media_response_assembler: MediaResponseAssembler

    async def handle(self, query: ImageSimilarityQuery) -> ListResult[SimilarityImageResult]:
        async with self.unit_of_work_factory.create() as uow:
            stmt = (
                select(ImageFeature)
                .join(Image, ImageFeature.image_id == Image.id)
                .join(Media, Media.content_id == Image.id)
                .where(Media.id == query.media_id)
            )
            result: Optional[ImageFeature] = (await uow.session.execute(stmt)).scalar_one_or_none()

            if not result:
                raise NotFoundError("找不到对应的图片特征", details={"media_id": query.media_id})

            # FIXME： 对于垃圾箱中的不应该放在这里把，这里增加 limit，再过滤，后面再优化
            # 为啥加 1, 因为第一项可能就是原图，后面如果优化掉了 * 2 仍然需要 +1 的，虽然现在 * 2 了不需要 +1 了
            top_k = (query.limit + 1) * 2
            match query.method:
                case SimilarMethod.vgg:
                    results = await self.similarity_service.search_image(
                        top_k=top_k,
                        feature_type="vgg",
                        feature=result.vgg_vec,
                    )
                case SimilarMethod.resnet:
                    results = await self.similarity_service.search_image(
                        top_k=top_k,
                        feature_type="resnet",
                        feature=result.resnet_vec,
                    )
                case SimilarMethod.phash:
                    results = await self.similarity_service.search_image(
                        top_k=top_k,
                        feature_type="phash",
                        feature=result.phash,
                    )
                case _:
                    raise NotImplemented

            items = await self._get_media_details_for_ids(
                id_type="media",
                session=uow.session,
                only_load={MediaType.IMAGE},
                ids=[item.id for item in results],
            )

            items = [item for item in items if not (item.is_trashed or item.deleted_at) and item.id != query.media_id]

            items = items[: query.limit]

            # 建映射
            id_to_item = {item.id: item for item in items}

            # 按 results 顺序排序 items
            sorted_items = [
                SimilarityImageResult(rank=r.rank, distance=r.distance, media=id_to_item[r.id])
                for r in results
                if r.id in id_to_item
            ]

            return ListResult[SimilarityImageResult].from_list(sorted_items)


# TODO 合并这两个方法
@register_query_handler(VideoSimilarityQuery)
@dataclass
class SimilarVideosQueryHandler(BaseMediaQueryService, HandlerProtocol):
    similarity_service: SimilarityService
    unit_of_work_factory: UnitOfWorkFactory
    media_response_assembler: MediaResponseAssembler

    async def handle(self, query: VideoSimilarityQuery) -> ListResult[SimilarityVideoResult]:
        async with self.unit_of_work_factory.create() as uow:
            stmt = (
                select(VideoFeature)
                .join(Video, VideoFeature.video_id == Video.id)
                .join(Media, Media.content_id == Video.id)
                .where(Media.id == query.media_id)
            )
            result: Optional[VideoFeature] = (await uow.session.execute(stmt)).scalar_one_or_none()

            if not result:
                raise NotFoundError("找不到对应的视频特征", details={"media_id": query.media_id})

            # FIXME： 对于垃圾箱中的不应该放在这里把，这里增加 limit，再过滤，后面再优化
            # 为啥加 1, 因为第一项可能就是原图，后面如果优化掉了 * 2 仍然需要 +1 的，虽然现在 * 2 了不需要 +1 了
            top_k = (query.limit + 1) * 2
            match query.method:
                case SimilarMethod.vgg:
                    results = await self.similarity_service.search_video(
                        top_k=top_k,
                        feature_type="vgg",
                        feature=result.vgg_vector,
                    )
                case SimilarMethod.resnet:
                    results = await self.similarity_service.search_video(
                        top_k=top_k,
                        feature_type="resnet",
                        feature=result.resnet_vector,
                    )
                case SimilarMethod.phash:
                    results = await self.similarity_service.search_video(
                        top_k=top_k,
                        feature_type="phash",
                        feature=result.phash,
                    )
                case _:
                    raise NotImplemented

            items = await self._get_media_details_for_ids(
                id_type="media",
                session=uow.session,
                only_load={MediaType.VIDEO},
                ids=[item.id for item in results],
            )

            items = [item for item in items if not (item.is_trashed or item.deleted_at) and item.id != query.media_id]

            items = items[: query.limit]

            # 建映射
            id_to_item = {item.id: item for item in items}

            # 按 results 顺序排序 items
            sorted_items = [
                SimilarityVideoResult(rank=r.rank, distance=r.distance, media=id_to_item[r.id])
                for r in results
                if r.id in id_to_item
            ]

            return ListResult[SimilarityVideoResult].from_list(sorted_items)


@register_query_handler(SimilarityClustersQuery)
@dataclass
class SimilarityClusterQueryHandler(BaseMediaQueryService, HandlerProtocol):
    unit_of_work_factory: UnitOfWorkFactory
    media_response_assembler: MediaResponseAssembler

    async def handle(self, query: SimilarityClustersQuery) -> PaginatedResult[MediaCluster]:
        async with self.unit_of_work_factory.create() as uow:
            # ✅ 1. 分页查询 cluster 列表
            base_stmt = select(SimilarityCluster).where(
                SimilarityCluster.algo == query.method, SimilarityCluster.type == query.type
            )

            stmt = (
                base_stmt.order_by(SimilarityCluster.id).offset(query.pager.get_offset()).limit(query.pager.get_limit())
            )
            clusters_result = await uow.session.execute(stmt)
            clusters = clusters_result.scalars().all()

            if not clusters:
                return PaginatedResult[MediaCluster].from_list([], total=0, pager=query.pager)

            # ✅ 2. 查询总数
            count_stmt = select(func.count()).select_from(base_stmt.subquery())
            total_count = await uow.session.scalar(count_stmt)

            # ✅ 3. 查询每个 cluster 的 media_id（取前 8）
            cluster_ids = [c.id for c in clusters]

            row_number = (
                func.row_number()
                .over(partition_by=SimilarityClusterMember.cluster_id, order_by=SimilarityClusterMember.media_id)
                .label("rn")
            )

            sub = (
                select(SimilarityClusterMember.cluster_id, SimilarityClusterMember.media_id, row_number)
                .join(Media, SimilarityClusterMember.media_id == Media.id)
                .where(SimilarityClusterMember.cluster_id.in_(cluster_ids))
                .where(Media.is_trashed == False)
            ).subquery()

            media_stmt = (
                select(sub.c.cluster_id, sub.c.media_id).where(sub.c.rn <= 8).order_by(sub.c.cluster_id, sub.c.media_id)
            )
            media_result = await uow.session.execute(media_stmt)
            media_rows = media_result.all()

            media_map: Dict[int, List[int]] = {}
            for cluster_id, media_id in media_rows:
                media_map.setdefault(cluster_id, []).append(media_id)

            # ✅ 4. 查询每个 cluster 的真实 media 数量
            count_stmt = (
                select(SimilarityClusterMember.cluster_id, func.count())
                .join(Media, SimilarityClusterMember.media_id == Media.id)
                .where(SimilarityClusterMember.cluster_id.in_(cluster_ids))
                .where(Media.is_trashed.is_(False), Media.deleted_at.is_(None))
                .group_by(SimilarityClusterMember.cluster_id)
            )
            count_result = await uow.session.execute(count_stmt)
            count_map = dict(count_result.all())  # cluster_id -> count

            # ✅ 5. 查询媒体详情并构造结果
            result = []
            for cluster in clusters:
                media_ids = media_map.get(cluster.id, [])
                items = await self._get_media_details_for_ids(ids=media_ids, session=uow.session)
                media_count = count_map.get(cluster.id, len(media_ids))
                if len(items) <= 1:
                    continue
                result.append(
                    MediaCluster(
                        id=cluster.id,
                        algo=cluster.algo,
                        created_at=cluster.created_at,
                        type=cluster.type,
                        items=items,
                        count=media_count,
                    )
                )

            return PaginatedResult[MediaCluster].from_list(result, total=total_count, pager=query.pager)


@register_query_handler(SimilarityMediaClusterQuery)
@dataclass
class SimilarityVideoClusterQueryHandler(BaseMediaQueryService, HandlerProtocol):
    unit_of_work_factory: UnitOfWorkFactory
    media_response_assembler: MediaResponseAssembler

    async def handle(self, query: SimilarityMediaClusterQuery) -> PaginatedResult[MediaResult]:
        async with self.unit_of_work_factory.create() as uow:
            stmt = (
                select(SimilarityCluster, SimilarityClusterMember.media_id)
                .select_from(SimilarityCluster)
                .join(SimilarityClusterMember, SimilarityCluster.id == SimilarityClusterMember.cluster_id)
                .join(Media, SimilarityClusterMember.media_id == Media.id)
                .where(SimilarityCluster.id == query.cluster_id)
                .where(Media.is_trashed.is_(False), Media.deleted_at.is_(None))
            )
            list_q = (
                stmt.offset(query.pager.get_offset())
                .limit(query.pager.get_limit())
                .order_by(SimilarityClusterMember.media_id)
            )
            result = await uow.session.execute(list_q)
            cluster_rows = result.all()

            if not cluster_rows:
                PaginatedResult[MediaResult].from_list(items=[], total=0, pager=query.pager)

            count_stmt = select(func.count()).select_from(stmt.subquery())
            total_count = await uow.session.scalar(count_stmt)

            media_ids = [row[1] for row in cluster_rows]
            items = await self._get_media_details_for_ids(ids=media_ids, session=uow.session)

            return PaginatedResult[MediaResult].from_list(items=items, total=total_count, pager=query.pager)
