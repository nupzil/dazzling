import asyncio

from sqlalchemy import select, update

import shared.utils
from infrastructure.config import ConfigManager
from infrastructure.persistence.models import Image, Video
from infrastructure.persistence.database.session import create_session_factory
from infrastructure.tracing import Timer


async def m():
    BATCH_SIZE = 500
    cm = ConfigManager()
    config = cm.get_config()
    engine, session_factory = create_session_factory(config.postgres_async_url)

    timer = Timer()

    async with session_factory() as session:
        result = await session.stream(select(Image).execution_options(stream_results=True))

        updates = []
        timer.mark("start")
        async for row in result.scalars():

            resolution_level = shared.utils.get_resolution_level(width=row.width, height=row.height)

            updates.append({"id": row.id, "resolution_level": resolution_level})

            if len(updates) >= BATCH_SIZE:
                timer.mark("commit new batch")
                await session.execute(update(Image), updates)
                print(f"Committed batch of {len(updates)} records")
                updates.clear()

        if updates:
            timer.mark("last batch")
            await session.execute(update(Image), updates)

        await session.commit()
        timer.mark("end")


if __name__ == "__main__":
    asyncio.run(m())

