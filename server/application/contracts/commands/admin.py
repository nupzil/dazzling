from typing import Optional, Literal

from pydantic import BaseModel, Field


class ImportMediaCommand(BaseModel):
    pass


class StartupImportQueueConsumeCommand(BaseModel):
    pass


class FindSimilarClusterCommand(BaseModel):
    task_type: Literal["image", "video"] = Field(..., description="任务类型: image 或 video")
    top_k: int = Field(default=10, description="候选搜索数量")
    threshold: float = Field(default=0.85, description="相似度阈值")
