from pydantic import Field
from typing import Optional, List

from application.contracts.commands import UploadMediaCommand, UploadedFileInfo
from application.contracts.queries import UploadPresignQuery
from application.contracts.queries.upload import UploadPresignItem
from interfaces.http.requests.base import BaseRequest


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
