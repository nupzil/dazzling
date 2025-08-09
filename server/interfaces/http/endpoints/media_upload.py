from typing import Annotated
from litestar.params import Body
from litestar import post, Controller

from core import Dispatcher
from interfaces.http.requests.media_upload import UploadMediaRequest, UploadPresignRequest
from interfaces.http.responses import UploadPresignResponse


class UploadController(Controller):
    path = "/upload"
    tags = ["Upload"]

    @post("/medias", summary="媒体文件已上传到 OSS 之后的通知", status_code=204)
    async def upload_medias(self, command_dispatcher: Dispatcher, data: Annotated[UploadMediaRequest, Body()]) -> None:
        await command_dispatcher.dispatch(data.into())

    @post("/presign", summary="获取 OSS 临时上传文件地址（有效期 30分钟）")
    async def upload_presign(
        self, query_dispatcher: Dispatcher, data: Annotated[UploadPresignRequest, Body()]
    ) -> UploadPresignResponse:
        result = await query_dispatcher.dispatch(data.into())
        return UploadPresignResponse.from_result(result)
