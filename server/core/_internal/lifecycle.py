from infrastructure.persistence.repositories import TaskRepository
from .context import AppContext
from .dependencies import build_dependencies

from infrastructure.idgen import Snowflake
from infrastructure.framework import Lifecycle
from infrastructure.scheduler import SchedulerService
from infrastructure.media.similarity_engine import SimilarityService
from shared.constants import IMPORT_TASK_QUEUE_NAME, DOMAIN_EVENT_QUEUE_NAME
from infrastructure.redis import create_sync_redis_client, create_redis_client
from infrastructure.storage.oss import MinioStorageClient, MinioSyncStorageClient
from infrastructure.storage.media_storage.media_file_discoverer import MediaFileDiscoverer
from infrastructure.persistence.unit_of_work import SyncUnitOfWorkFactory, UnitOfWorkFactory
from application.services.media_import.media_import_orchestrator import MediaImportOrchestrator
from infrastructure.persistence.database import create_sync_session_factory, create_session_factory
from application.services.media_import.media_processing_coordinator import MediaProcessingCoordinator
from infrastructure.messaging import RabbitMQEventBus, create_rabbitmq_connection, RabbitMQPushQueue


class AppLifecycle(Lifecycle[AppContext]):

    async def setup(self, context: AppContext) -> None:
        # === 1. 基础组件初始化 ===
        config = context.config_manager.get_config()
        context.scheduler_service = SchedulerService()
        context.idgen = Snowflake(machine_id=config.instance_id)

        # === 2. 存储服务初始化（MinIO）===
        context.object_storage_sync_client = MinioSyncStorageClient(
            endpoint=config.minio_endpoint,
            access_key=config.minio_access_key,
            secret_key=config.minio_secret_key,
        )
        context.object_storage_client = MinioStorageClient(
            endpoint=config.minio_endpoint,
            access_key=config.minio_access_key,
            secret_key=config.minio_secret_key,
        )

        # === 3. 数据库初始化（engine + session factory）===
        context.sync_engine, sync_session_factory = create_sync_session_factory(config.postgres_sync_url)
        context.async_engine, async_session_factory = create_session_factory(config.postgres_async_url)

        # === 4. 数据访问服务 ===
        context.unit_of_work_factory = UnitOfWorkFactory(async_session_factory)
        context.sync_unit_of_work_factory = SyncUnitOfWorkFactory(sync_session_factory)

        # === 5. Redis 客户端（同步 + 异步）===
        context.redis_sync = create_sync_redis_client(url=config.redis_url)
        context.redis_async = create_redis_client(url=config.redis_url)

        # 消息队列
        context.rabbitmq = await create_rabbitmq_connection(amqp_url=config.amqp_url)
        # 领域事件创建 - 需要在应用层启动
        context.event_bus = RabbitMQEventBus(context.rabbitmq, DOMAIN_EVENT_QUEUE_NAME)
        # 导入任务使用的消息队列
        context.import_task_queue = RabbitMQPushQueue(connection=context.rabbitmq, queue_name=IMPORT_TASK_QUEUE_NAME)

        # 大模型相关
        context.similarity_service = SimilarityService(uow_factory=context.unit_of_work_factory)

        # 应用层的服务
        context.media_processing_coordinator = MediaProcessingCoordinator(
            max_workers=1,
            idgen=context.idgen,
            redis_sync=context.redis_sync,
            config_manager=context.config_manager,
            similarity_service=context.similarity_service,
            sync_unit_of_work_factory=context.sync_unit_of_work_factory,
            object_storage_sync_client=context.object_storage_sync_client,
        )

        context.media_import_orchestrator = MediaImportOrchestrator(
            event_bus=context.event_bus,
            config_manager=context.config_manager,
            import_task_queue=context.import_task_queue,
            media_file_discoverer=MediaFileDiscoverer(),
            task_repo=TaskRepository(uow_factory=context.sync_unit_of_work_factory)
        )

        # 构建依赖
        context.dependencies = await build_dependencies(context)

        # === 7. 服务启动 ===
        context.similarity_service.load_model()
        await context.similarity_service.rebuild_index()

        # 建立连接（此时不会去拉数据，需要事件触发才会真正的消费）
        await context.import_task_queue.connect()

    async def shutdown(self, context: AppContext) -> None:
        # === 1. 停止服务 ===
        # 尝试停止导入线程
        context.media_processing_coordinator.stop()
        # 停止定时任务
        await context.scheduler_service.shutdown()
        # 停止领域事件
        await context.event_bus.close()

        # 断开 mq 链接
        await context.event_bus.close()
        await context.import_task_queue.close()
        await context.rabbitmq.close()

        # === 2. 释放 Redis 连接 ===
        context.redis_sync.shutdown()
        await context.redis_async.shutdown()

        # === 3. 释放数据库连接 ===
        context.sync_engine.dispose()
        await context.async_engine.dispose()
