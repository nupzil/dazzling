from typing import List

from pydantic import BaseModel, Field


class UploadPresignResponseItem(BaseModel):
    key: str = Field(..., description="存储对象的路径或键")
    upload_url: str = Field(..., description="预签名上传地址")


class UploadPresignResult(BaseModel):
    uploads: List[UploadPresignResponseItem] = Field(..., description="文件上传信息列表")
