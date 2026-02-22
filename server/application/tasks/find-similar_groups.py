import logging
from dataclasses import dataclass
from infrastructure.scheduler import TaskDefinition
from apscheduler.triggers.interval import IntervalTrigger
from core import TaskHandlerProtocol, register_task_handler
from infrastructure.media.similarity_engine import SimilarityService

_logger = logging.getLogger(__name__)


@register_task_handler
@dataclass
class FindSimilarClusterTask(TaskHandlerProtocol):
    similarity_service: SimilarityService

    def get_task_definition(self) -> TaskDefinition:
        return TaskDefinition(
            max_instances=1,
            replace_existing=True,
            id="find_similar_cluster",
            name="find similar cluster",
            trigger=IntervalTrigger(minutes=480),
            func=self.handle,
        )

    async def handle(self):
        # TODO 配置化，接口触发
        try:
            await self.similarity_service.build_image_similarity_cluster(thresholds=0.75, top_k=5)
            await self.similarity_service.build_video_similarity_cluster(thresholds=0.85, top_k=5)
        except Exception as e:
            _logger.exception("构建相似图集时发生错误", exc_info=e)
