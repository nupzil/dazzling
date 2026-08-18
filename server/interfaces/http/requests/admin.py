from typing import Literal, Optional, List

from pydantic import Field

from application.contracts.commands.admin import FindSimilarClusterCommand, UploadedFileInfo, UploadMediaCommand
from application.contracts.queries.upload import UploadPresignItem, UploadPresignQuery
from interfaces.http.requests.base import BaseRequest


class FindSimilarClusterRequest(BaseRequest):

    task_type: Literal["image", "video"] = Field(..., description="任务类型: image 或 video")
    top_k: int = Field(default=10, description="候选搜索数量")
    threshold: float = Field(default=0.85, description="相似度阈值")

    def into(self) -> FindSimilarClusterCommand:
        return FindSimilarClusterCommand(task_type=self.task_type, top_k=self.top_k, threshold=self.threshold)



class UploadedFileInfoRequest(BaseRequest):
    filename: str = Field(..., description="原始文件名")
    object_name: str = Field(..., description="OSS 上传后的对象名")

    def into(self) -> UploadedFileInfo:
        return UploadedFileInfo(filename=self.filename, object_name=self.object_name)


class UploadMediaRequest(BaseRequest):
    title: Optional[str] = Field(default="用户上传", description="批任务标题")
    files: List[UploadedFileInfoRequest] = Field(..., description="上传到 OSS 的文件信息列表")

    def into(self) -> UploadMediaCommand:
        return UploadMediaCommand(title=self.title, files=[item.into() for item in self.files])


class UploadPresignRequestItem(BaseRequest):
    filename: str = Field(..., description="原始文件名")
    content_type: str = Field(..., description="文件 mimetype")

    def into(self) -> UploadPresignItem:
        return UploadPresignItem(filename=self.filename, content_type=self.content_type)


class UploadPresignRequest(BaseRequest):
    files: List[UploadPresignRequestItem] = Field(..., description="待生成预签名的文件列表")

    def into(self) -> UploadPresignQuery:
        return UploadPresignQuery(files=[item.into() for item in self.files])
