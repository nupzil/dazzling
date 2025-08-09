import io
import os
import tempfile
import uuid
import logging
from pathlib import Path
from typing import BinaryIO
from minio import Minio as MinioSync
from miniopy_async.commonconfig import CopySource, ObjectConditionalReadArgs

from infrastructure.storage.oss.interface import ObjectStorageSyncClient

logger = logging.getLogger(__name__)


class MinioSyncStorageClient(ObjectStorageSyncClient):
    def __init__(self, endpoint: str, access_key: str, secret_key: str):
        self._client = MinioSync(secure=False, endpoint=endpoint, access_key=access_key, secret_key=secret_key)

    def download_to_path(self, *, bucket: str, object_key: str, file_path: str) -> None:
        target_path = Path(file_path)
        if target_path.exists():
            target_path.unlink()
        with tempfile.TemporaryDirectory() as tmp_dir:
            temp_file = Path(tmp_dir) / f"{uuid.uuid4()}.tmp"
            self._client.fget_object(bucket_name=bucket, object_name=object_key, file_path=str(temp_file))
            # 不相信它的处理，自己处理临时文件，需要保证临时目录与 target 时在同一个磁盘！
            os.rename(temp_file, target_path)

    def delete_object(self, *, bucket: str, object_key: str) -> None:
        self._client.remove_object(bucket, object_key)

    def move_object(self, *, source_bucket: str, target_bucket: str, source_key: str, target_key: str) -> None:
        result = self._client.copy_object(
            object_name=target_key,
            bucket_name=target_bucket,
            source=CopySource.of(ObjectConditionalReadArgs(bucket_name=source_bucket, object_name=source_key)),
        )

        logger.info(f"Object '{source_key}' copied to '{target_bucket}/{target_key}'. ETag: {result.etag}")
        self._client.remove_object(source_bucket, source_key)
        logger.info(f"Original object '{source_bucket}/{source_key}' removed.")

    def object_exists(self, *, bucket: str, object_key: str) -> bool:
        try:
            # 应该检查一下文件是否存在
            # 如果存在，就存在意料之外的错误
            self._client.stat_object(bucket, object_key)
            return True
        except Exception as e:
            if "NoSuchKey" in str(e):
                return False
            raise e

    def upload_file(self, *, bucket: str, object_key: str, file_path: str, overwrite: bool = False) -> None:
        if not overwrite and self.object_exists(bucket=bucket, object_key=object_key):
            return
        self._client.fput_object(bucket, object_key, file_path)

    def upload_bytes(self, *, bucket: str, object_key: str, data: bytes, overwrite: bool = False) -> None:
        if not overwrite and self.object_exists(bucket=bucket, object_key=object_key):
            return
        buffer: BinaryIO = io.BytesIO(data)
        self._client.put_object(bucket_name=bucket, object_name=object_key, data=buffer, length=len(data))
