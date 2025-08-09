import logging
from pathlib import Path
from dataclasses import dataclass
from sqlalchemy import select, delete
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from apscheduler.triggers.date import DateTrigger
from apscheduler.triggers.interval import IntervalTrigger

from infrastructure.config import ConfigManager
from infrastructure.scheduler import TaskDefinition
from core import TaskHandlerProtocol, register_task_handler
from infrastructure.storage.oss import ObjectStorageClient
from infrastructure.persistence.models import Image, Media, Video
from infrastructure.storage.media_storage import MediaPathResolver
from infrastructure.persistence.unit_of_work import UnitOfWorkFactory
from shared.utils.timezone import now_utc

_logger = logging.getLogger(__name__)


# 启动 1 小时后触发一次-清理过期的文件
@register_task_handler
@dataclass
class RebuildFaissIndexTask(TaskHandlerProtocol):
    config_manager: ConfigManager
    media_path_resolver: MediaPathResolver
    unit_of_work_factory: UnitOfWorkFactory
    object_storage_client: ObjectStorageClient

    async def handle(
        self,
    ):
        await cleanup_marked_deletions_task(
            config_manager=self.config_manager,
            media_path_resolver=self.media_path_resolver,
            unit_of_work_factory=self.unit_of_work_factory,
            object_storage_client=self.object_storage_client,
        )

    def get_task_definition(self) -> TaskDefinition:
        return TaskDefinition(
            max_instances=1,
            func=self.handle,
            replace_existing=True,
            id="cleanup_marked_deletions2",
            name="clean pending delete files2",
            trigger=DateTrigger(run_date=now_utc() + timedelta(hours=1)),
        )


# 24 小时触发一次-清理过期的文件
@register_task_handler
@dataclass
class RebuildFaissIndexTask(TaskHandlerProtocol):
    config_manager: ConfigManager
    media_path_resolver: MediaPathResolver
    unit_of_work_factory: UnitOfWorkFactory
    object_storage_client: ObjectStorageClient

    async def handle(
        self,
    ):
        await cleanup_marked_deletions_task(
            config_manager=self.config_manager,
            media_path_resolver=self.media_path_resolver,
            unit_of_work_factory=self.unit_of_work_factory,
            object_storage_client=self.object_storage_client,
        )

    def get_task_definition(self) -> TaskDefinition:
        return TaskDefinition(
            max_instances=1,
            func=self.handle,
            replace_existing=True,
            id="cleanup_marked_deletions",
            name="clean pending delete files",
            trigger=IntervalTrigger(hours=24),
        )


async def cleanup_marked_deletions_task(
    config_manager: ConfigManager,
    media_path_resolver: MediaPathResolver,
    unit_of_work_factory: UnitOfWorkFactory,
    object_storage_client: ObjectStorageClient,
):
    try:
        async with unit_of_work_factory.create() as uow:
            await _cleanup_deleted_image_media_content(session=uow.session, media_path_resolver=media_path_resolver)
            await _cleanup_deleted_video_media_content(
                session=uow.session,
                config_manager=config_manager,
                media_path_resolver=media_path_resolver,
                object_storage_client=object_storage_client,
            )
    except Exception as e:
        _logger.error(f"清理过期文件发生错误：{e}")


async def _cleanup_deleted_image_media_content(*, session: AsyncSession, media_path_resolver: MediaPathResolver):
    result = await session.execute(
        select(Image.id, Image.rel_path)
        .select_from(Image)
        .join(Media, Media.content_id == Image.id)
        .where(Media.deleted_at.isnot(None))
    )

    rows = result.all()
    for id_, rel_path in rows:
        path: Path = media_path_resolver.rel_path_to_abs_path(rel_path)

        try:
            # ✅ 文件必须先删成功，如果不存在则抛异常
            path.unlink(missing_ok=False)
        except FileNotFoundError:
            # ✅ 文件不存在，继续删数据（幂等保证）
            pass
        except Exception as e:
            # ❌ 文件删除失败，保留数据，等待下次重试
            _logger.error(f"[视频] 删除文件失败，跳过：{path} - {e}")
            continue

        # ✅ 文件删除成功（或文件已不存在），再删数据库数据
        await session.execute(delete(Media).where(Media.content_id == id_))
        await session.execute(delete(Image).where(Image.id == id_))


async def _cleanup_deleted_video_media_content(
    *,
    session: AsyncSession,
    config_manager: ConfigManager,
    media_path_resolver: MediaPathResolver,
    object_storage_client: ObjectStorageClient,
):
    config = config_manager.get_config()
    result = await session.execute(
        select(Video.id, Video.rel_path, Video.cover_object)
        .select_from(Video)
        .join(Media, Media.content_id == Video.id)
        .where(Media.deleted_at.isnot(None))
    )

    rows = result.all()
    for id_, rel_path, cover_object in rows:
        path: Path = media_path_resolver.rel_path_to_abs_path(rel_path)

        try:
            # ✅ 文件必须先删成功，如果不存在则抛异常
            path.unlink(missing_ok=False)
        except FileNotFoundError:
            # ✅ 文件不存在，继续删数据（幂等保证）
            pass
        except Exception as e:
            # ❌ 文件删除失败，保留数据，等待下次重试
            _logger.error(f"[视频] 删除文件失败，跳过：{path} - {e}")
            continue
        try:
            await object_storage_client.delete_object(bucket=config.minio_bucket, object_key=cover_object)
        except Exception as e:
            _logger.warning(f"OSS 封面删除失败: {rel_path}, 错误: {e}")
            # ❌ 封面删除失败，保留数据，等待下次重试
            continue

            # ✅ 文件删除成功（或文件已不存在），再删数据库数据
        await session.execute(delete(Media).where(Media.content_id == id_))
        await session.execute(delete(Video).where(Video.id == id_))
