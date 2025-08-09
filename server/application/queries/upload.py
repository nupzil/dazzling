import uuid
from typing import List
from dataclasses import dataclass

from infrastructure.config import ConfigManager
from core import register_query_handler, HandlerProtocol
from application.contracts.queries import UploadPresignQuery
from shared.utils.url_mapper import replace_url_prefix
from application.contracts.results import UploadPresignResult
from infrastructure.storage.oss import ObjectStorageClient
from application.contracts.results.upload import UploadPresignResponseItem


@register_query_handler(UploadPresignQuery)
@dataclass
class UploadPresignQueryHandler(HandlerProtocol):
    config_manager: ConfigManager
    object_storage_client: ObjectStorageClient

    async def handle(self, query: UploadPresignQuery) -> UploadPresignResult:
        config = self.config_manager.get_config()
        signs: List[UploadPresignResponseItem] = []
        for item in query.files:
            object_key = f"upload/{uuid.uuid4()}-{item.filename}"
            key, upload_url = await self.object_storage_client.generate_presigned_put(
                ttl_secs=30 * 60,
                object_key=object_key,
                bucket=config.minio_temp_bucket,
            )
            upload_url_gateway = replace_url_prefix(upload_url, config.oss_public_url)

            signs.append(UploadPresignResponseItem(key=key, upload_url=upload_url_gateway))
        return UploadPresignResult(uploads=signs)
