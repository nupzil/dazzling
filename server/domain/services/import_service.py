from infrastructure.idgen import IDGen
from infrastructure.config import ConfigManager
from shared.exceptions import AlreadyExistsError, BaseAppError
from infrastructure.media.tools.image.hashing import get_sha1
from infrastructure.storage.oss import ObjectStorageSyncClient
from infrastructure.persistence.repositories import MediaImportRepository
from infrastructure.media.similarity_engine import SimilarityService
from domain.value_objects.supported_media_type import SupportedMediaType
from domain.services.media_import import ImageProcessor, VideoProcessor
from infrastructure.storage.media_storage.media_fs import MediaStorageFS


class MediaImportTaskProcessService:
    def __init__(
        self,
        idgen: IDGen,
        config_manager: ConfigManager,
        import_repo: MediaImportRepository,
        similarity_service: SimilarityService,
        object_storage_sync_client: ObjectStorageSyncClient,
    ):
        self.import_repo = import_repo
        media_storage = MediaStorageFS(config_manager=config_manager)
        self.image_processor = ImageProcessor(
            idgen=idgen,
            import_repo=import_repo,
            media_storage=media_storage,
            similarity_service=similarity_service,
        )
        self.video_processor = VideoProcessor(
            idgen=idgen,
            import_repo=import_repo,
            media_storage=media_storage,
            config_manager=config_manager,
            similarity_service=similarity_service,
            object_storage_sync_client=object_storage_sync_client,
        )

    def process_media(self, file_path: str):
        mimetype = SupportedMediaType(file_path)

        # 判断文件是否支持
        if not mimetype.is_supported():
            raise UnsupportedMimeType(
                f"暂未支持的媒体类型: {mimetype.mimetype}",
                details={
                    "file-path": file_path,
                    "mimetype": mimetype.mimetype,
                },
            )

        # 计算文件的 sha1 hash 判断是否存在
        sha1 = get_sha1(mimetype.file_path)
        # FIXME 拦截效果不好，不少内容比较相似但是是时间信息的不同，甚至字节数都一样的文件，会跳过这里
        # 会被 cover 那里拦截，但是这样导入错误需要关注了
        if self.import_repo.exists_by_sha1(sha1_hash=sha1):
            raise AlreadyExistsError(
                message="需要导入的媒体已存在！",
                details={
                    "sha1": sha1,
                    "file-path": file_path,
                },
            )

        if mimetype.is_image():
            self.image_processor.process(smt=mimetype)
        elif mimetype.is_video():
            self.video_processor.process(smt=mimetype)
        else:
            raise UnsupportedMimeType(
                f"暂未支持的媒体类型: {mimetype.mimetype}",
                details={
                    "file-path": file_path,
                    "mimetype": mimetype.mimetype,
                },
            )


class UnsupportedMimeType(BaseAppError):
    http_status = 415
    code = "UNSUPPORTED_MIME_TYPE"
