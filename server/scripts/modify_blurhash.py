import asyncio
from pathlib import Path

from sqlalchemy import select, update

from infrastructure.config import ConfigManager
from infrastructure.persistence.models import Image, Video
from infrastructure.persistence.database.session import create_session_factory
from infrastructure.media.tools.image.hashing import get_blurhash
from infrastructure.storage.media_storage.media_path_resolver import MediaPathResolver
from infrastructure.tracing import Timer
from infrastructure.storage.oss.minio_sync_client import MinioSyncStorageClient


async def m():
    BATCH_SIZE = 500
    cm = ConfigManager()
    config = cm.get_config()
    engine, session_factory = create_session_factory(config.postgres_async_url)

    path_resolver = MediaPathResolver(config_manager=cm)

    oss = MinioSyncStorageClient(
        endpoint=config.minio_endpoint,
        access_key=config.minio_access_key,
        secret_key=config.minio_secret_key,
    )

    timer = Timer()

    async with session_factory() as session:
        result = await session.stream(select(Video).execution_options(stream_results=True))

        updates = []
        timer.mark("start")
        async for row in result.scalars():
            path = Path("~/Desktop/temp").expanduser() / row.cover_object
            oss.download_to_path(
                bucket=config.minio_bucket,
                object_key=row.cover_object,
                file_path=str(path),
            )
            hash_value = get_blurhash(str(path))
            path.unlink()
            updates.append({"id": row.id, "blur_hash": hash_value})

            if len(updates) >= BATCH_SIZE:
                timer.mark("commit new batch")
                await session.execute(update(Video), updates)
                print(f"Committed batch of {len(updates)} records")
                updates.clear()

        if updates:
            timer.mark("last batch")
            await session.execute(update(Video), updates)

        await session.commit()
        timer.mark("end")


if __name__ == "__main__":
    asyncio.run(m())

