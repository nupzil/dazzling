from sqlalchemy import Engine
from redis import Redis as RedisSync
from aio_pika import RobustConnection
from redis.asyncio import Redis as RedisAsync
from sqlalchemy.ext.asyncio import AsyncEngine

from infrastructure.idgen import IDGen
from .dependencies import Dependencies
from infrastructure.config import ConfigManager
from infrastructure.framework import ContextAbstract
from infrastructure.scheduler import SchedulerService
from infrastructure.media.similarity_engine import SimilarityService
from infrastructure.messaging import RabbitMQEventBus, RabbitMQPushQueue
from infrastructure.storage.oss import ObjectStorageClient, ObjectStorageSyncClient
from application.services import MediaProcessingCoordinator, MediaImportOrchestrator
from infrastructure.persistence.unit_of_work import SyncUnitOfWorkFactory, UnitOfWorkFactory


class AppContext(ContextAbstract):
    """
    一般来说需要有状态的（如：setup、shutdown）服务才放在 context 除非它非常通用。
    其他的实例应该放在 dependencies 内
    """

    # 基础设施服务
    idgen: IDGen
    config_manager: ConfigManager
    scheduler_service: SchedulerService

    # 可复用的实例
    dependencies: Dependencies

    # 事件总线
    event_bus: RabbitMQEventBus

    # 消息队列
    rabbitmq: RobustConnection
    import_task_queue: RabbitMQPushQueue

    # oss 客户端
    object_storage_client: ObjectStorageClient
    object_storage_sync_client: ObjectStorageSyncClient

    # 数据库
    sync_engine: Engine
    async_engine: AsyncEngine
    unit_of_work_factory: UnitOfWorkFactory
    sync_unit_of_work_factory: SyncUnitOfWorkFactory

    # redis
    redis_sync: RedisSync
    redis_async: RedisAsync

    # 基础设施服务
    similarity_service: SimilarityService

    # 应用层服务
    # 添加导入任务的服务
    media_import_orchestrator: MediaImportOrchestrator
    # 消费导入任务的服务
    media_processing_coordinator: MediaProcessingCoordinator
