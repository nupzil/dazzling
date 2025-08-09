from dataclasses import dataclass
from typing import List, Optional

from sqlalchemy import select, func
from sqlalchemy.orm import selectinload

from application.contracts.results import VideoMediaResult, ImageMediaResult
from infrastructure.persistence.models import Media, Image, Video
from infrastructure.persistence.unit_of_work import UnitOfWorkFactory
from application.assembler.media_response_assembler import MediaResponseAssembler


@dataclass
class RandomQueryService:
    unit_of_work_factory: UnitOfWorkFactory
    media_response_assembler: MediaResponseAssembler

    async def get_all_image_ids(self) -> List[int]:
        async with self.unit_of_work_factory.create() as uow:
            result = await uow.session.execute(
                (
                    select(Media.id)
                    .select_from(Media)
                    .join(Media.image)
                    .where(Media.is_trashed.is_(False), Media.deleted_at.is_(None))
                )
            )
            return result.scalars().all()

    async def get_all_video_ids(self) -> List[int]:
        async with self.unit_of_work_factory.create() as uow:
            result = await uow.session.execute(
                (
                    select(Media.id)
                    .select_from(Media)
                    .join(Media.video)
                    .where(Media.is_trashed.is_(False), Media.deleted_at.is_(None))
                )
            )
            return result.scalars().all()

    async def get_image_by_ids(self, ids: List[int]) -> List[ImageMediaResult]:
        async with self.unit_of_work_factory.create() as uow:
            stmt = (
                select(Media)
                .join(Media.image)
                .where(Media.id.in_(ids))  # type:ignore
                .options(
                    selectinload(Media.image),
                    selectinload(Media.tags),
                    selectinload(Media.groups),
                )
            )
            result = await uow.session.execute(stmt)
            items = result.scalars().all()
            return await self.media_response_assembler.to_media_response(items=items)

    async def get_rel_path_by_id(self, media_id: int) -> Optional[str]:
        async with self.unit_of_work_factory.create() as uow:
            stmt = (
                select(func.coalesce(Image.rel_path, Video.rel_path))
                .select_from(Media)
                .outerjoin(Media.image)
                .outerjoin(Media.video)
                .where(Media.id == media_id)
            )
            result = await uow.session.execute(stmt)
            return result.scalar_one_or_none()

    async def get_video_by_ids(self, ids: List[int]) -> List[VideoMediaResult]:
        async with self.unit_of_work_factory.create() as uow:
            stmt = (
                select(Media)
                .join(Media.video)
                .where(Media.id.in_(ids))  # type:ignore
                .options(
                    selectinload(Media.video),
                    selectinload(Media.tags),
                    selectinload(Media.groups),
                )
            )
            result = await uow.session.execute(stmt)
            items = result.scalars().all()
            return await self.media_response_assembler.to_media_response(items=items)
