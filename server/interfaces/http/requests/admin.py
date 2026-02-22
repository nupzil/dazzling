from typing import Literal, Any

from pydantic import Field

from application.contracts.commands.admin import FindSimilarClusterCommand
from interfaces.http.requests.base import BaseRequest


class FindSimilarClusterRequest(BaseRequest):

    task_type: Literal["image", "video"] = Field(..., description="任务类型: image 或 video")
    top_k: int = Field(default=10, description="候选搜索数量")
    threshold: float = Field(default=0.85, description="相似度阈值")

    def into(self) -> FindSimilarClusterCommand:
        return FindSimilarClusterCommand(task_type=self.task_type, top_k=self.top_k, threshold=self.threshold)
