from typing import Optional, List

from pydantic import BaseModel, Field


class UploadedFileInfo(BaseModel):
    filename: str = Field(..., description="原始文件名")
    object_name: str = Field(..., description="OSS 上传后的对象名")


class UploadMediaCommand(BaseModel):
    title: Optional[str] = Field(default="用户上传", description="批任务标题")
    files: List[UploadedFileInfo] = Field(..., description="上传到 OSS 的文件信息列表")


class UpdateMediaCommand(BaseModel):
    media_id: int = Field(..., description="媒体 ID")
    description: Optional[str] = Field(None, description="媒体描述")
