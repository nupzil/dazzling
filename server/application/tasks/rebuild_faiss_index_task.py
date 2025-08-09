from dataclasses import dataclass

from infrastructure.scheduler import TaskDefinition
from apscheduler.triggers.interval import IntervalTrigger
from core import register_task_handler, TaskHandlerProtocol
from infrastructure.media.similarity_engine import SimilarityService


# TODO 搞个配置表，将这些时间间隔，都移动到配置中


# 重建 faiss index
@register_task_handler
@dataclass
class RebuildFaissIndexTask(TaskHandlerProtocol):
    similarity_service: SimilarityService

    def get_task_definition(self) -> TaskDefinition:
        return TaskDefinition(
            max_instances=1,
            replace_existing=True,
            id="rebuild_faiss_index",
            name="rebuild faiss index",
            trigger=IntervalTrigger(minutes=360),
            func=self.similarity_service.rebuild_index,
        )
