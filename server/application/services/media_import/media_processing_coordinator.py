import logging

import redis

from infrastructure.idgen import IDGen
from infrastructure.config import ConfigManager
from infrastructure.redis.redis_lock import SimpleRedisLock
from infrastructure.storage.oss import ObjectStorageSyncClient
from infrastructure.media.similarity_engine import SimilarityService
from infrastructure.persistence.repositories import MediaImportRepository, TaskRepository
from infrastructure.persistence.unit_of_work import SyncUnitOfWorkFactory
from domain.services.import_service import MediaImportTaskProcessService
from infrastructure.workers.thread_manager import ThreadWorkerManager, Worker
from application.services.media_import.media_import_processor import MediaTaskProcessor

logger = logging.getLogger(__name__)


class MediaProcessingCoordinator:
    def __init__(
        self,
        idgen: IDGen,
        max_workers: int,
        redis_sync: redis.Redis,
        config_manager: ConfigManager,
        similarity_service: SimilarityService,
        object_storage_sync_client: ObjectStorageSyncClient,
        sync_unit_of_work_factory: SyncUnitOfWorkFactory,
    ):
        self.idgen = idgen
        self.config_manager = config_manager
        self.similarity_service = similarity_service
        self.object_storage_sync_client = object_storage_sync_client
        self.sync_unit_of_work_factory = sync_unit_of_work_factory
        self._manager = ThreadWorkerManager(
            worker_factory=self.worker_factory,
            max_workers=max_workers,
            idle_timeout=config_manager.get_config().import_thread_idle_exit_time,
        )
        self.lock_mgr = SimpleRedisLock(redis=redis_sync, lock_prefix="import_lock", default_timeout=60 * 60 * 1)

    def worker_factory(self, worker_id: int) -> Worker:
        import_repo = MediaImportRepository(uow_factory=self.sync_unit_of_work_factory)
        upload_service = MediaImportTaskProcessService(
            idgen=self.idgen,
            import_repo=import_repo,
            config_manager=self.config_manager,
            # todo 现在复用了 similarity_service 不过内部使用的是同步无副作用的方法，后面切换吧
            similarity_service=self.similarity_service,
            object_storage_sync_client=self.object_storage_sync_client,
        )
        return MediaTaskProcessor(
            worker_id=worker_id,
            lock_mgr=self.lock_mgr,
            media_import_repo=import_repo,
            upload_service=upload_service,
            config_manager=self.config_manager,
            object_storage_sync_client=self.object_storage_sync_client,
            task_repo=TaskRepository(uow_factory=self.sync_unit_of_work_factory),
        )

    def start(self):
        print("启动任务消费线程")
        self._manager.start()

    def stop(self):
        self._manager.stop()
