import time
import logging
from pathlib import Path

from PIL import Image
import numpy as np
from typing import List, Tuple, Literal, Union

from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.media.similarity_engine.similarity_cluster import (
    build_phash_similarity_clusters,
    build_vector_similarity_clusters,
)
from infrastructure.persistence.models.similarity_cluster import SimilarityCluster, SimilarityClusterMember
from shared import constants
from infrastructure.persistence.repositories import ImageRepository, VideoRepository
from infrastructure.persistence.unit_of_work import UnitOfWorkFactory
from infrastructure.media.similarity_engine.extractor_service import FeatureExtractorService
from infrastructure.persistence.repositories.image_repository import ImageFeatureResult
from infrastructure.persistence.repositories.video_repository import VideoFeatureResult
from infrastructure.media.similarity_engine.index.interfaces import SimilarityResult
from infrastructure.media.similarity_engine.index.faiss_index import FaissIndexService
from infrastructure.media.similarity_engine.index.faiss_phash_index import FaissPhashIndexService
from shared.enums import MediaType

_logger = logging.getLogger(__name__)


class SimilarityService:

    def __init__(self, uow_factory: UnitOfWorkFactory):
        self.resnet_dimension = 2048
        self._uow_factory = uow_factory
        self.vgg_dimension = constants.VGG_FEATURE_DIM

        # 图片相关
        self._image_vgg_index = FaissIndexService(dim=self.vgg_dimension)
        self._image_phash_index = FaissPhashIndexService(phash_bit_length=256)
        self._image_resnet_index = FaissIndexService(dim=self.resnet_dimension)

        # 视频相关
        self._video_vgg_index = FaissIndexService(dim=self.vgg_dimension)
        self._video_phash_index = FaissPhashIndexService(phash_bit_length=256)
        self._video_resnet_index = FaissIndexService(dim=self.resnet_dimension)

        # 特征提取
        self._feature_extractor_service = FeatureExtractorService(vgg_dim=self.vgg_dimension)

    def load_model(self):
        self._feature_extractor_service.load_model()

    async def rebuild_index(self):
        start_time = time.time()
        _logger.info("rebuild faiss index start")
        try:
            async with self._uow_factory.create() as uow:
                hash_items: List[Tuple[int, str]] = []
                vgg_vecs_with_ids: List[Tuple[int, np.ndarray]] = []
                resnet_vecs_with_ids: List[Tuple[int, np.ndarray]] = []
                async for row in ImageRepository.stream_query_image_features(
                    session=uow.session
                ):  # type:ImageFeatureResult
                    hash_items.append((row.media_id, row.phash))
                    vgg_vecs_with_ids.append((row.media_id, np.array(row.vgg_vec, dtype=np.float32)))
                    resnet_vecs_with_ids.append((row.media_id, np.array(row.resnet_vec, dtype=np.float32)))

                self._image_phash_index.rebuild(hash_list=hash_items)
                self._image_vgg_index.rebuild(features=vgg_vecs_with_ids)
                self._image_resnet_index.rebuild(features=resnet_vecs_with_ids)

                hash_items: List[Tuple[int, str]] = []
                vgg_vecs_with_ids: List[Tuple[int, np.ndarray]] = []
                resnet_vecs_with_ids: List[Tuple[int, np.ndarray]] = []
                async for row in VideoRepository.stream_query_video_features(
                    session=uow.session
                ):  # type:VideoFeatureResult
                    hash_items.append((row.media_id, row.phash))
                    vgg_vecs_with_ids.append((row.media_id, np.array(row.vgg_vec, dtype=np.float32)))
                    resnet_vecs_with_ids.append((row.media_id, np.array(row.resnet_vec, dtype=np.float32)))

                self._video_phash_index.rebuild(hash_list=hash_items)
                self._video_vgg_index.rebuild(features=vgg_vecs_with_ids)
                self._video_resnet_index.rebuild(features=resnet_vecs_with_ids)

                _logger.info(f"rebuild faiss index complete time: {time.time() - start_time} sec")
        except Exception as e:
            _logger.error(f"rebuild faiss index fail error: {e}")
            # 定时任务中不应该继续抛出错误了吧

    def extractor_feature(
        self,
        *,
        input_: Union[str, Path, Image.Image, np.ndarray],
        feature_type: Literal["vgg", "resnet"],
    ) -> List[float]:
        if feature_type not in {"vgg", "resnet"}:
            raise ValueError(f"Unsupported feature type: {feature_type}")

        match feature_type:
            case "vgg":
                return self._feature_extractor_service.vgg.extract_feature(input_=input_)
            case "resnet":
                return self._feature_extractor_service.resNet.extract_feature(input_=input_)
            case _:
                raise NotImplemented

    async def search_image(
        self,
        top_k: int,
        feature: Union[str, List[float], np.ndarray],
        feature_type: Literal["phash", "vgg", "resnet"],
    ) -> List[SimilarityResult]:
        if feature_type == "phash":
            if not isinstance(feature, str):
                raise TypeError("phash feature must be a string")
        elif feature_type in {"vgg", "resnet"}:
            if isinstance(feature, list):
                feature = np.array(feature, dtype=np.float32)
            elif not isinstance(feature, np.ndarray):
                raise TypeError(f"{feature_type} feature must be a list or ndarray")
        else:
            raise ValueError(f"Unsupported feature type: {feature_type}")

        match feature_type:
            case "phash":
                return self._image_phash_index.search(phash_hex=feature, top_k=top_k)
            case "vgg":
                return self._image_vgg_index.search(vector=feature, top_k=top_k)
            case "resnet":
                return self._image_resnet_index.search(vector=feature, top_k=top_k)
            case _:
                raise NotImplemented

    async def search_video(
        self,
        top_k: int,
        feature: Union[str, List[float], np.ndarray],
        feature_type: Literal["phash", "vgg", "resnet"],
    ) -> List[SimilarityResult]:
        if feature_type == "phash":
            if not isinstance(feature, str):
                raise TypeError("phash feature must be a string")
        elif feature_type in {"vgg", "resnet"}:
            if isinstance(feature, list):
                feature = np.array(feature, dtype=np.float32)
            elif not isinstance(feature, np.ndarray):
                raise TypeError(f"{feature_type} feature must be a list or ndarray")
        else:
            raise ValueError(f"Unsupported feature type: {feature_type}")

        match feature_type:
            case "phash":
                return self._video_phash_index.search(phash_hex=feature, top_k=top_k)
            case "vgg":
                return self._video_vgg_index.search(vector=feature, top_k=top_k)
            case "resnet":
                return self._video_resnet_index.search(vector=feature, top_k=top_k)
            case _:
                raise NotImplemented

    async def build_image_similarity_cluster(self, thresholds: float, top_k: int):
        async def insert_clusters(session: AsyncSession, type: MediaType, clusters: List[List[int]], algo: str) -> None:
            for media_ids in clusters:
                cluster = SimilarityCluster.create(algo=algo, type=type)
                session.add(cluster)
                await session.flush()  # 生成 cluster.id

                # 批量插入媒体成员
                medias = [SimilarityClusterMember.create(cluster_id=cluster.id, media_id=mid) for mid in media_ids]
                session.add_all(medias)

        async with self._uow_factory.create() as uow:
            phash_sources: List[Tuple[int, str]] = []
            vgg_sources: List[Tuple[int, np.ndarray]] = []
            resnet_sources: List[Tuple[int, np.ndarray]] = []
            async for row in ImageRepository.stream_query_image_features(
                session=uow.session
            ):  # type:ImageFeatureResult
                phash_sources.append((row.media_id, row.phash))
                vgg_sources.append((row.media_id, np.array(row.vgg_vec, dtype=np.float32)))
                resnet_sources.append((row.media_id, np.array(row.resnet_vec, dtype=np.float32)))

            # 1. 计算三种特征的图集
            phash_clusters, phash_edges = build_phash_similarity_clusters(
                top_k=top_k,
                threshold=thresholds,
                sources=phash_sources,
                faiss_index=self._image_phash_index,
            )
            vgg_clusters, vgg_edges = build_vector_similarity_clusters(
                top_k=top_k,
                threshold=thresholds,
                sources=vgg_sources,
                faiss_index=self._image_vgg_index,
            )
            resnet_clusters, resnet_edges = build_vector_similarity_clusters(
                top_k=top_k,
                threshold=thresholds,
                sources=resnet_sources,
                faiss_index=self._image_resnet_index,
            )

            # 2. 删除旧数据（按feature_type）
            for feature_type in ["phash", "vgg", "resnet"]:
                await uow.session.execute(
                    delete(SimilarityCluster)
                    .filter(SimilarityCluster.algo == feature_type)
                    .filter(SimilarityCluster.type == MediaType.IMAGE)
                )

            # 3. 插入所有图集数据
            await insert_clusters(uow.session, type=MediaType.IMAGE, clusters=phash_clusters, algo="phash")
            await insert_clusters(uow.session, type=MediaType.IMAGE, clusters=vgg_clusters, algo="vgg")
            await insert_clusters(uow.session, type=MediaType.IMAGE, clusters=resnet_clusters, algo="resnet")

    async def build_video_similarity_cluster(self, thresholds: float, top_k: int):
        async def insert_clusters(session: AsyncSession, type: MediaType, clusters: List[List[int]], algo: str) -> None:
            for media_ids in clusters:
                cluster = SimilarityCluster.create(algo=algo, type=type)
                session.add(cluster)
                await session.flush()  # 生成 cluster.id

                # 批量插入媒体成员
                medias = [SimilarityClusterMember.create(cluster_id=cluster.id, media_id=mid) for mid in media_ids]
                session.add_all(medias)

        async with self._uow_factory.create() as uow:
            phash_sources: List[Tuple[int, str]] = []
            vgg_sources: List[Tuple[int, np.ndarray]] = []
            resnet_sources: List[Tuple[int, np.ndarray]] = []
            async for row in VideoRepository.stream_query_video_features(
                session=uow.session
            ):  # type:VideoFeatureResult
                phash_sources.append((row.media_id, row.phash))
                vgg_sources.append((row.media_id, np.array(row.vgg_vec, dtype=np.float32)))
                resnet_sources.append((row.media_id, np.array(row.resnet_vec, dtype=np.float32)))

            # 1. 计算三种特征的图集
            phash_clusters, phash_edges = build_phash_similarity_clusters(
                top_k=top_k,
                threshold=thresholds,
                sources=phash_sources,
                faiss_index=self._video_phash_index,
            )
            vgg_clusters, vgg_edges = build_vector_similarity_clusters(
                top_k=top_k,
                threshold=thresholds,
                sources=vgg_sources,
                faiss_index=self._video_vgg_index,
            )
            resnet_clusters, resnet_edges = build_vector_similarity_clusters(
                top_k=top_k,
                threshold=thresholds,
                sources=resnet_sources,
                faiss_index=self._video_resnet_index,
            )

            # 2. 删除旧数据（按feature_type）
            for feature_type in ["phash", "vgg", "resnet"]:
                await uow.session.execute(
                    delete(SimilarityCluster)
                    .filter(SimilarityCluster.algo == feature_type)
                    .filter(SimilarityCluster.type == MediaType.VIDEO)
                )

            # 3. 插入所有图集数据
            await insert_clusters(uow.session, type=MediaType.VIDEO, clusters=phash_clusters, algo="phash")
            await insert_clusters(uow.session, type=MediaType.VIDEO, clusters=vgg_clusters, algo="vgg")
            await insert_clusters(uow.session, type=MediaType.VIDEO, clusters=resnet_clusters, algo="resnet")
