from dataclasses import dataclass

from infrastructure.config import ConfigManager
from infrastructure.storage.oss.interface import ObjectStorageClient, URLResolver


@dataclass
class OSSURLResolver(URLResolver):
    config_manager: ConfigManager
    object_storage_client: ObjectStorageClient

    async def resolve_url(self, bucket: str, object_name: str) -> str:
        config = self.config_manager.get_config()
        return await self.object_storage_client.generate_url(
            bucket=bucket,
            object_key=object_name,
            expires=int(config.url_ttl),
        )
