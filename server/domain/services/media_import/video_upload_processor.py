from typing import Tuple
from dataclasses import dataclass

from domain.repositories.media_import_repo import IMediaImportRepository
from shared.enums import MediaType
from infrastructure.idgen import IDGen
from infrastructure.config import ConfigManager
from domain.value_objects import SupportedMediaType
from shared.utils.resolution import get_resolution_level
from infrastructure.storage.oss import ObjectStorageSyncClient
from infrastructure.storage.media_storage import MediaStorageFS
from infrastructure.media.similarity_engine import SimilarityService
from domain.services.media_import.video_cover_service import VideoCoverService
from domain.services.media_import.video_frame_analyzer import VideoFrameAnalyzer
from infrastructure.media.tools.video.metadata import VideoMetadata, get_video_metadata
from infrastructure.media.tools.image.sharpness import compute_avg_sharpness_from_scores
from infrastructure.persistence.models import Media, Video, VideoFeature, VideoFrameFeature
from domain.services.media_import.video_feature_fusion_service import VideoFeatureFusionService


@dataclass
class VideoProcessor:

    def __init__(
        self,
        idgen: IDGen,
        config_manager: ConfigManager,
        media_storage: MediaStorageFS,
        import_repo: IMediaImportRepository,
        similarity_service: SimilarityService,
        object_storage_sync_client: ObjectStorageSyncClient,
    ):
        self.idgen = idgen
        self.import_repo = import_repo
        self.media_storage = media_storage
        self.feature_fusion_service = VideoFeatureFusionService()
        self.video_cover_service = VideoCoverService(
            config_manager=config_manager,
            object_storage_sync_client=object_storage_sync_client,
        )
        self.video_frame_analyzer = VideoFrameAnalyzer(similarity_service=similarity_service)

    def build_video_entities(
        self,
        blurhash: str,
        cover_object: str,
        fusion_phash: str,
        fusion_method: str,
        sharpness_score: float,
        metadata: VideoMetadata,
        vgg_feature_dimension: int,
        resnet_feature_dimension: int,
        smt: SupportedMediaType,
        vgg_feature_vector: list[float],
        resnet_feature_vector: list[float],
    ) -> Tuple[Media, Video, VideoFeature]:
        # 获取全局唯一的 int64 ID
        video_id = self.idgen.generate_id()
        media_id = self.idgen.generate_id()

        media = Media.create(
            id=media_id,
            type=MediaType.VIDEO,
            content_id=video_id,
            file_size=metadata.file_size,
        )

        # 先获取相对路径，后面再 copy
        rel_path = self.media_storage.build_rel_path(sha1=metadata.sha1, smt=smt)

        video = Video.create(
            id=video_id,
            rel_path=rel_path,
            sha1=metadata.sha1,
            width=metadata.width,
            height=metadata.height,
            duration=metadata.duration,
            file_name=metadata.file_name,
            file_size=metadata.file_size,
            mime_type=smt.mimetype,
            extension=smt.guess_extension(),
            blur_hash=blurhash,
            cover_object=cover_object,
            sharpness_score=sharpness_score,
            codec=metadata.codec,
            bitrate=metadata.bitrate,
            frame_rate=metadata.frame_rate,
            frame_count=metadata.frame_count,
            container_format=metadata.container_format,
            resolution_level=get_resolution_level(width=metadata.width, height=metadata.height),
        )

        video_feature = VideoFeature.create(
            video_id=video.id,
            phash=fusion_phash,
            vgg_dim=vgg_feature_dimension,
            resnet_dim=resnet_feature_dimension,
            vgg_vector=vgg_feature_vector,
            resnet_vector=resnet_feature_vector,
            fusion_method=fusion_method,
        )

        return media, video, video_feature

    def process(self, smt: SupportedMediaType):
        assert smt.is_video(), "Expected video mimetype"
        assert smt.is_supported(), "Unsupported mimetype"

        # 提取视频元数据
        metadata = get_video_metadata(smt.file_path)

        # 分析视频关键帧数据
        result = self.video_frame_analyzer.analyze(file_path=smt.file_path, metadata=metadata)

        # 上传封面图（选最清晰帧）
        cover = self.video_cover_service.select_and_upload(result.frames)

        # 融合视频特征向量
        phash = self.feature_fusion_service.fuse_phash(result.phash_list)
        vgg_vector = self.feature_fusion_service.fuse(result.vgg_features)
        resnet_vector = self.feature_fusion_service.fuse(result.resnet_features)

        # 特征融合算法
        fusion_method = self.feature_fusion_service.fusion_method

        # 通过关键帧计算平均清晰度分数
        fusion_sharpness_score = compute_avg_sharpness_from_scores(result.sharpness_scores)
        # TODO：清晰度融合多指标加权重计算：平均清晰度、平均比特率、帧率、分辨率

        # 关键帧特征维度
        media, video, video_feature = self.build_video_entities(
            smt=smt,
            metadata=metadata,
            fusion_phash=phash,
            blurhash=cover.blur_hash,
            fusion_method=fusion_method,
            cover_object=cover.cover_object,
            vgg_feature_vector=vgg_vector,
            resnet_feature_vector=resnet_vector,
            sharpness_score=fusion_sharpness_score,
            vgg_feature_dimension=result.vgg_dimension,
            resnet_feature_dimension=result.resnet_dimension,
        )

        # 关键帧数据库模型
        frame_models = [
            VideoFrameFeature.create(
                video_id=video.id,
                index=item.index,
                phash=item.phash,
                vgg_vec=item.vgg_vec,
                vgg_dim=result.vgg_dimension,
                resnet_vec=item.resnet_vec,
                resnet_dim=result.resnet_dimension,
                sharpness=item.sharpness,
                timestamp=item.timestamp,
            )
            for item in result.frame_models
        ]

        self.media_storage.save(sha1=video.sha1, smt=smt)

        # 保存图片数据到数据库
        self.import_repo.insert_video_media(
            media=media,
            video=video,
            frame_features=frame_models,
            video_feature=video_feature,
        )
