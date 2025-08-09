import asyncio
import random
from collections import deque
from pathlib import Path
from typing import Optional

from application.assembler.media_response_assembler import MediaResponseAssembler
from application.contracts.common import ListResult
from application.contracts.results import VideoMediaResult, ImageMediaResult
from application.contracts.results.values import ImageMediaAggregate
from application.services.random_media.query_service import RandomQueryService
from infrastructure.persistence.unit_of_work import UnitOfWorkFactory
from infrastructure.storage.media_storage import MediaPathResolver


class RandomMediaService:
    def __init__(
        self,
        *,
        media_path_resolver: MediaPathResolver,
        unit_of_work_factory: UnitOfWorkFactory,
        media_response_assembler: MediaResponseAssembler,
    ):
        self.lock = asyncio.Lock()
        self._image_pool: deque[int] = deque()
        self._video_pool: deque[int] = deque()
        self.media_path_resolver = media_path_resolver
        self.media_response_assembler = media_response_assembler
        self.random_query_service = RandomQueryService(
            unit_of_work_factory=unit_of_work_factory,
            media_response_assembler=media_response_assembler,
        )

    async def get_random_image(self, limit=10) -> ListResult[ImageMediaResult]:
        limit = min(max(limit, 1), 50)
        async with self.lock:
            # 可能存在 limit 不会被访问，就进行下一轮了
            if len(self._image_pool) < limit:
                ids = await self.random_query_service.get_all_image_ids()
                random.shuffle(ids)
                self._image_pool = deque(ids)
        if len(self._image_pool) == 0:
            return ListResult.from_list([])
        ids = [self._image_pool.popleft() for _ in range(min(limit, len(self._image_pool)))]
        items = await self.random_query_service.get_image_by_ids(ids)
        return ListResult[ImageMediaResult].from_list(items)

    async def pick_random_image_path(self) -> Optional[Path]:
        async with self.lock:
            # 可能存在 limit 不会被访问，就进行下一轮了
            if len(self._image_pool) == 0:
                ids = await self.random_query_service.get_all_image_ids()
                random.shuffle(ids)
                self._image_pool = deque(ids)

        if len(self._image_pool) == 0:
            return None

        rel_path = await self.random_query_service.get_rel_path_by_id(media_id=self._image_pool.popleft())
        return self.media_path_resolver.rel_path_to_abs_path(rel_path=rel_path)

    async def get_random_video(self, limit=10) -> ListResult[VideoMediaResult]:
        limit = min(max(limit, 1), 50)
        async with self.lock:
            # 可能存在 limit 不会被访问，就进行下一轮了
            if len(self._video_pool) < limit:
                ids = await self.random_query_service.get_all_video_ids()
                random.shuffle(ids)
                self._video_pool = deque(ids)
            ids = [self._video_pool.popleft() for _ in range(min(limit, len(self._video_pool)))]
        return ListResult.from_list(await self.random_query_service.get_video_by_ids(ids))
