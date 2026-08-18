from typing import Literal, Optional, List

from pydantic import BaseModel, Field


class ImportMediaCommand(BaseModel):
    pass


class StartupImportQueueConsumeCommand(BaseModel):
    pass


class FindSimilarClusterCommand(BaseModel):
    task_type: Literal["image", "video"] = Field(..., description="任务类型: image 或 video")
    top_k: int = Field(default=10, description="候选搜索数量")
    threshold: float = Field(default=0.85, description="相似度阈值")


class UploadedFileInfo(BaseModel):
    filename: str = Field(..., description="原始文件名")
    object_name: str = Field(..., description="OSS 上传后的对象名")


class UploadMediaCommand(BaseModel):
    title: Optional[str] = Field(default="用户上传", description="批任务标题")
    files: List[UploadedFileInfo] = Field(..., description="上传到 OSS 的文件信息列表")

