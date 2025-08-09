from typing import List
from pydantic import Field, BaseModel


class UploadPresignItem(BaseModel):
    filename: str = Field(..., description="原始文件名")
    content_type: str = Field(..., description="文件 mimetype")


class UploadPresignQuery(BaseModel):
    files: List[UploadPresignItem] = Field(..., description="待生成预签名的文件列表")
