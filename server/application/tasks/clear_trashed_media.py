import logging
import pytz
from datetime import timedelta
from dataclasses import dataclass
from sqlalchemy import update, and_, func
from apscheduler.triggers.cron import CronTrigger

from infrastructure.persistence.models import Media
from infrastructure.persistence.unit_of_work import UnitOfWorkFactory
from infrastructure.scheduler import TaskDefinition
from core import register_task_handler, TaskHandlerProtocol

_logger = logging.getLogger(__name__)


@register_task_handler
@dataclass
class ClearTrashedMediaTask(TaskHandlerProtocol):
    unit_of_work_factory: UnitOfWorkFactory

    def get_task_definition(self) -> TaskDefinition:
        beijing_tz = pytz.timezone("Asia/Shanghai")

        return TaskDefinition(
            max_instances=1,
            replace_existing=True,
            id="ClearTrashedMedia",
            name="clear trashed media",
            trigger=CronTrigger(hour=0, minute=30, timezone=beijing_tz),
            func=self.handle,
        )

    async def handle(self):
        try:
            thirty_days_ago = func.now() - timedelta(days=30)
            async with self.unit_of_work_factory.create() as uow:
                stmt = (
                    update(Media)
                    .where(
                        and_(Media.is_trashed.is_(True), Media.trashed_at < thirty_days_ago, Media.deleted_at.is_(None))
                    )
                    .values(deleted_at=func.now(), is_trashed=False)
                )

                result = await uow.session.execute(stmt)
                _logger.info(f"已归档 {result.rowcount} 个超过30天的回收站媒体")
        except Exception as e:
            _logger.error(f"清理回收站发生错误：{e}", exc_info=True)
