import logging

import shared.enums
from domain.entities import TaskEntity
from infrastructure.config import ConfigManager
from application.contracts.commands import UploadMediaCommand
from application.messages import MediaProcessingMessage
from application.events.events import MediaImportTaskEnqueued
from infrastructure.persistence.repositories import TaskRepository
from infrastructure.messaging import RabbitMQPushQueue, RabbitMQEventBus
from infrastructure.persistence.unit_of_work import UnitOfWorkFactory
from infrastructure.storage.media_storage.media_file_discoverer import MediaFileDiscoverer

logger = logging.getLogger(__name__)


class MediaImportOrchestrator:
    def __init__(
        self,
        *,
        task_repo: TaskRepository,
        event_bus: RabbitMQEventBus,
        config_manager: ConfigManager,
        import_task_queue: RabbitMQPushQueue,
        media_file_discoverer: MediaFileDiscoverer,
    ):
        self.task_repo = task_repo
        self.event_bus = event_bus
        self.config_manager = config_manager
        self.import_task_queue = import_task_queue
        self.media_file_discoverer = media_file_discoverer

    async def touch_import(self, session_factory: UnitOfWorkFactory) -> dict[str, int]:
        config = self.config_manager.get_config()

        # 扫描出所有支持的媒体文件类型
        # todo 不支持的数目因该输出到响应吗？
        supported_files = self.media_file_discoverer.scan_directory(source_dir=config.import_source_path)

        if not supported_files:
            return {}

        # 移动到待处理文件目录
        successful_moves, failed_moves = self.media_file_discoverer.move_files_to_pending(
            supported_files, config.import_pending_path
        )

        # 创建一个批任务进度
        progress = TaskEntity(title="从目录批量导入媒体", total=len(supported_files), fail=len(failed_moves))
        async with session_factory.create() as uow:
            progress = await self.task_repo.insert(session=uow.session, entity=progress)

        # 添加到导入任务队列
        # ⚠️ Replace direct publish with outbox insertion
        # TODO 采用发件箱机制可以尽可能的实现事务性
        for original_path, pending_path in successful_moves.items():
            task = MediaProcessingMessage.create_import_task(batch_id=progress.id, file_path=str(pending_path))
            await self.import_task_queue.publish(task.to_dict())
            # print(f"AppService: 为文件 {original_path.name} 创建任务 {task.id}")

        # 触发导入事件
        await self.event_bus.publish(
            MediaImportTaskEnqueued(progress_id=progress.id, source=shared.enums.ImportSourceType.DIR)
        )
        return {
            "progress_id": progress.id,
            "total_files_scanned": len(supported_files),
            "total_files_moved_successfully": len(successful_moves),
            "total_files_failed_to_move": len(failed_moves),
            "total_tasks_enqueued": len(successful_moves),
        }

    async def upload_files(self, command: UploadMediaCommand, session_factory: UnitOfWorkFactory):
        if not command.files:
            logger.warning("No files uploaded for import")
            return None

        # 创建一个批任务进度
        progress = TaskEntity(title="从目录批量导入媒体", total=len(command.files))
        async with session_factory.create() as uow:
            progress = await self.task_repo.insert(session=uow.session, entity=progress)

        # 添加到导入任务队列
        for file in command.files:
            task = MediaProcessingMessage.create_upload_task(batch_id=progress.id, object_name=file.object_name)
            await self.import_task_queue.publish(task.to_dict())

        # 触发导入事件
        await self.event_bus.publish(
            MediaImportTaskEnqueued(progress_id=progress.id, source=shared.enums.ImportSourceType.OSS)
        )
        return progress.id
