from typing import Tuple
from dataclasses import dataclass

from domain.repositories.media_import_repo import IMediaImportRepository
from shared.enums import MediaType
from infrastructure.idgen import IDGen
from domain.value_objects import SupportedMediaType
from shared.utils.resolution import get_resolution_level
from infrastructure.media.tools.image.metadata import get_image_info
from infrastructure.media.similarity_engine import SimilarityService
from infrastructure.media.tools.image.feature import get_image_features
from infrastructure.persistence.models import Media, Image, ImageFeature
from infrastructure.storage.media_storage.media_fs import MediaStorageFS


@dataclass
class ImageProcessor:
    idgen: IDGen
    import_repo: IMediaImportRepository
    media_storage: MediaStorageFS
    similarity_service: SimilarityService

    def _prepare_image_entities(self, smt: SupportedMediaType) -> Tuple[Media, Image, ImageFeature]:
        # 获取全局唯一的 int64 ID
        image_id = self.idgen.generate_id()
        media_id = self.idgen.generate_id()

        # 获取图片信息
        metadata = get_image_info(smt.file_path)

        # 计算图片特征
        hash_result = get_image_features(img_path=smt.file_path)
        vgg_result = self.similarity_service.extractor_feature(input_=smt.file_path, feature_type="vgg")
        resnet_result = self.similarity_service.extractor_feature(input_=smt.file_path, feature_type="resnet")

        # 先获取相对路径，后面再 copy
        rel_path = self.media_storage.build_rel_path(sha1=metadata.sha1, smt=smt)

        media = Media.create(
            id=media_id,
            content_id=image_id,
            type=MediaType.IMAGE,
            file_size=metadata.file_size,
        )

        image = Image.create(
            id=image_id,
            rel_path=rel_path,
            sha1=metadata.sha1,
            file_size=metadata.file_size,
            file_name=metadata.file_name,
            width=metadata.width,
            height=metadata.height,
            mime_type=smt.mimetype,
            blur_hash=metadata.blur_hash,
            extension=smt.guess_extension(),
            sharpness_score=metadata.sharpness_score,
            resolution_level=get_resolution_level(width=metadata.width, height=metadata.height),
        )

        image_feature = ImageFeature.create(
            vgg_vec=vgg_result,
            resnet_vec=resnet_result,
            image_id=image.id,
            phash=hash_result.phash,
            dhash=hash_result.dhash,
            ahash=hash_result.ahash,
            vgg_dim=self.similarity_service.vgg_dimension,
            resnet_dim=self.similarity_service.resnet_dimension,
        )
        return media, image, image_feature

    def process(self, smt: SupportedMediaType):
        assert smt.is_image(), "Expected image mimetype"
        assert smt.is_supported(), "Unsupported mimetype"

        media, image, image_feature = self._prepare_image_entities(smt=smt)

        self.media_storage.save(sha1=image.sha1, smt=smt)

        # 保存图片数据到数据库
        self.import_repo.insert_image_media(media=media, image=image, image_feature=image_feature)
