import io
import os
import tempfile
import uuid
import logging
from pathlib import Path
from typing import Dict, BinaryIO
from datetime import timedelta

from miniopy_async import Minio
from miniopy_async.commonconfig import CopySource, ObjectConditionalReadArgs

from infrastructure.storage.oss.interface import ObjectStorageClient

logger = logging.getLogger(__name__)


class MinioStorageClient(ObjectStorageClient):

    def __init__(self, endpoint: str, access_key: str, secret_key: str):
        self._client = Minio(secure=False, endpoint=endpoint, access_key=access_key, secret_key=secret_key)

    async def upload_file(self, *, bucket: str, object_key: str, file_path: str, overwrite: bool = False) -> None:
        if not overwrite and await self.object_exists(bucket=bucket, object_key=object_key):
            return
        await self._client.fput_object(bucket, object_key, file_path)

    async def upload_bytes(self, *, bucket: str, object_key: str, data: bytes, overwrite: bool = False) -> None:
        if not overwrite and await self.object_exists(bucket=bucket, object_key=object_key):
            return
        buffer: BinaryIO = io.BytesIO(data)
        await self._client.put_object(bucket_name=bucket, object_name=object_key, data=buffer, length=len(data))

    async def object_exists(self, *, bucket: str, object_key: str) -> bool:
        try:
            # 应该检查一下文件是否存在
            # 如果存在，就存在意料之外的错误
            await self._client.stat_object(bucket, object_key)
            return True
        except Exception as e:
            if "NoSuchKey" in str(e):
                return False
            raise e

    # 下载对象存储的文件到本地
    async def download_to_path(self, *, bucket: str, object_key: str, file_path: str) -> None:
        target_path = Path(file_path)
        if target_path.exists():
            target_path.unlink()

        with tempfile.TemporaryDirectory() as tmp_dir:
            temp_file = Path(tmp_dir) / f"{uuid.uuid4()}.tmp"
            await self._client.fget_object(bucket_name=bucket, object_name=object_key, file_path=str(temp_file))
            # 不相信它的处理，自己处理临时文件，需要保证临时目录与 target 时在同一个磁盘！
            os.rename(temp_file, target_path)

    async def delete_object(self, *, bucket: str, object_key: str) -> None:
        await self._client.remove_object(bucket, object_key)

    # 获取对象存储一个文件的在线 URL 地址，需要设置有效期
    async def generate_url(self, *, bucket: str, object_key: str, expires: int) -> str:
        url = await self._client.get_presigned_url("GET", bucket, object_key, expires=timedelta(seconds=expires))
        return url

    # 获取一个前端上传文件使用到的参数
    async def generate_presigned_put(self, bucket: str, object_key: str, ttl_secs: int = 60 * 30) -> tuple[str, str]:
        upload_url = await self._client.presigned_put_object(
            bucket_name=bucket, object_name=object_key, expires=timedelta(seconds=ttl_secs)
        )
        return object_key, upload_url

    # 批量换取对象存储的文件 URL 地址
    # 返回字典，key 是 object_name，value 是 URL 地址
    # 这里并没有使用并发的请求，而是顺序请求，后续可以考虑使用并发请求
    async def generate_urls(self, *, bucket: str, object_keys: list[str], expires: int) -> Dict[str, str]:
        urls = {}
        for object_name in object_keys:
            urls[object_name] = await self.generate_url(bucket=bucket, object_key=object_name, expires=expires)
        return urls

    # 跨桶移动
    async def move_object(self, *, source_bucket: str, target_bucket: str, source_key: str, target_key: str) -> None:
        result = await self._client.copy_object(
            object_name=target_key,
            bucket_name=target_bucket,
            source=CopySource.of(ObjectConditionalReadArgs(bucket_name=source_bucket, object_name=source_key)),
        )
        logger.info(f"Object '{source_key}' copied to '{target_bucket}/{target_key}'. ETag: {result.etag}")
        await self._client.remove_object(source_bucket, source_key)
        logger.info(f"Original object '{source_bucket}/{source_key}' removed.")
