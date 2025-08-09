from typing import List

from pydantic import Field

from application.contracts.results.upload import UploadPresignResult, UploadPresignResponseItem
from interfaces.http.responses.base import BaseResponse


class UploadPresignItemResponse(BaseResponse):
    object_key: str = Field(..., description="文件在存储服务中的唯一路径或名称")
    upload_url: str = Field(..., description="用于上传文件的预签名URL，具有一定时效性")

    @staticmethod
    def from_result(result: "UploadPresignResponseItem") -> "UploadPresignItemResponse":
        response = UploadPresignItemResponse(object_key=result.key, upload_url=result.upload_url)
        return response


class UploadPresignResponse(BaseResponse):
    uploads: List[UploadPresignItemResponse] = Field(
        ..., description="一个列表，包含每个待上传文件的详细信息（如存储路径和上传URL）"
    )

    @staticmethod
    def from_result(result: "UploadPresignResult") -> "UploadPresignResponse":
        response = UploadPresignResponse(
            uploads=[UploadPresignItemResponse.from_result(item) for item in result.uploads]
        )
        return response
