import os
import json
import logging
import threading
from _queue import Empty
from pathlib import Path

from domain.repositories.media_import_repo import IMediaImportRepository
from infrastructure.tracing import Timer
from shared.enums import ImportSourceType
from infrastructure.config import ConfigManager
from shared.constants import IMPORT_TASK_QUEUE_NAME
from infrastructure.workers.thread_manager import Worker
from domain.services.import_service import MediaImportTaskProcessService
from infrastructure.redis.redis_lock import SimpleRedisLock
from application.messages import MediaProcessingMessage
from infrastructure.storage.oss import ObjectStorageSyncClient
from infrastructure.persistence.repositories import TaskRepository
from infrastructure.messaging import create_sync_rabbitmq_connection, RabbitMQSyncPullQueue

logger = logging.getLogger(__name__)


class MediaTaskProcessor(Worker):
    def __init__(
        self,
        worker_id: int,
        lock_mgr: SimpleRedisLock,
        task_repo: TaskRepository,
        media_import_repo: IMediaImportRepository,
        config_manager: ConfigManager,
        upload_service: MediaImportTaskProcessService,
        object_storage_sync_client: ObjectStorageSyncClient,
    ):
        self.task_repo = task_repo
        self.media_import_repo = media_import_repo
        self.worker_id = worker_id
        self.lock_mgr = lock_mgr
        self.config_manager = config_manager
        self.upload_service = upload_service
        self.object_storage_sync_client = object_storage_sync_client
        # TODO CPU 密集型任务会导致心跳断开，这里使用一个长一些的心跳，后续有时间再想办法
        self.connection = create_sync_rabbitmq_connection(
            # 30 分钟心跳
            heartbeat=60 * 30,
            amqp_url=config_manager.get_config().amqp_url,
        )
        self.timer = Timer()
        self.pull_queue = RabbitMQSyncPullQueue(connection=self.connection, queue_name=IMPORT_TASK_QUEUE_NAME)
        self.timer.mark("init queue")
        self.pull_queue.connect()
        self.timer.mark("queue connect")

    def _lock_key(self, task: MediaProcessingMessage):
        return f"import:{task.download_key}"

    def clean(self) -> None:
        self.pull_queue.close()
        if self.connection is not None and self.connection.is_open:
            self.connection.close()

    # TODO 每个文件都创建子任务，方便查询状态，否则失败的只能去日志获取原因了。
    def try_fetch_one_task_and_execute(self, stop_flag: threading.Event) -> None:
        # 先不检查 stop_flag 是否终止
        logger.info("尝试拉取任务")
        self.timer.mark("try exec")
        delivery_tag, json_str = self.pull_queue.blocking_get(timeout=30)
        self.timer.mark("get task")
        if delivery_tag is None or json_str is None:
            logger.info("超时未获取到任务")
            raise Empty()

        task = MediaProcessingMessage.from_dict(json.loads(json_str))
        # 分布式锁，消息幂等处理
        acquired, lock = self.lock_mgr.acquire(self._lock_key(task))
        logger.info("拉取到一个任务，尝试获取分布式锁.")
        if not acquired:
            self.pull_queue.reject(delivery_tag=delivery_tag)
            self.media_import_repo.save_import_error(
                error_info={
                    "batch_id": task.batch_id,
                    "file_path": task.file_path,
                    "object_name": task.object_name,
                    "source_type": task.source_type,
                    "error_reason": f"分布式锁冲突：{self._lock_key(task)}",
                }
            )
            logger.warning(f"[Worker-{self.worker_id}] 🚫 Locked, skipped task {task.id}")
            logger.warning("可能存在上传重复文件或并发冲突，任务已跳过（锁被其他 worker 占用）")
        try:
            self.task_repo.mark_processing(task.batch_id, message=f"子任务 {task.id} 开始处理")
            logger.info(f"[Worker-{self.worker_id}] Processing task {task.id}...")
            self.process_task(task=task)
            logger.info(f"[Worker-{self.worker_id}] ✅ Task {task.id} done")
            self.task_repo.update_progress(task.batch_id, success_count=1, message=f"子任务 {task.id} 完成")
            self.pull_queue.ack(delivery_tag=delivery_tag)
        except Exception as e:
            self.pull_queue.reject(delivery_tag=delivery_tag)
            self.task_repo.update_progress(task.batch_id, fail_count=1, message=f"子任务 {task.id} 失败: {e}")
            self.media_import_repo.save_import_error(
                error_info={
                    "batch_id": task.batch_id,
                    "file_path": task.file_path,
                    "object_name": task.object_name,
                    "source_type": task.source_type,
                    "error_reason": str(e),
                }
            )
            logger.exception(f"[Worker-{self.worker_id}] ❌ Failed task {task.id}: {e}")
        finally:
            lock.release()

    def process_task(self, *, task: MediaProcessingMessage) -> None:
        config = self.config_manager.get_config()
        if task.source_type == ImportSourceType.OSS and task.object_name is not None:
            # 检查文件是否下载下来了
            file_path = config.import_pending_path / task.object_name
            # 只检查文件是否存在即可，因为 rename 命令是原子的，这个目录内的文件都会是完整的
            # 并且路径中使用的是 sha1 hash 也是唯一的（object_name=sha1）
            if not file_path.exists():
                # 将文件从 oss 中下载下来
                self.object_storage_sync_client.download_to_path(
                    # 要求 object_name 是 sha1 hash
                    object_key=task.object_name,
                    bucket=config.minio_temp_bucket,
                    file_path=str(config.import_pending_path / task.object_name),
                )
        elif task.source_type == ImportSourceType.DIR and task.file_path is not None:
            # 此时的文件也是存在于 IMPORT_PENDING_DIR 目录的，但是文件名不是使用的 sha1
            file_path = Path(task.file_path)
            if not file_path.exists():
                raise ValueError(f"not found file {file_path}")
        else:
            raise ValueError(f"not supper source type {task}")

        logger.info(f"Processing task {task.id} from {task.source_type}, file: {file_path}")
        # 不同媒体类型的处理逻辑已封装在领域服务中（如按 MIME 类型分流）
        # 注意：若运行在 Docker 中，确保临时目录（用于下载中转）能正确创建及自动清理
        self.upload_service.process_media(file_path=str(file_path))
        # 导入完成删除
        os.unlink(file_path)
        # 删除 oss 占用的存储
        if task.object_name:
            self.object_storage_sync_client.delete_object(bucket=config.minio_temp_bucket, object_key=task.object_name)
