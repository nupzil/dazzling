from dataclasses import dataclass

from sqlalchemy import select, func, update
from sqlalchemy.orm import selectinload, joinedload

from application.assembler import MediaResponseAssembler
from application.contracts.queries.media2 import ColdDiscoveryQuery, GlobalRandomMediaQuery, HotTopMediaQuery
from core import register_query_handler, HandlerProtocol
from application.contracts.results import MediaResult
from infrastructure.persistence.models import Media
from infrastructure.persistence.models.media_stats import MediaSignals
from infrastructure.persistence.unit_of_work import UnitOfWorkFactory


@register_query_handler(ColdDiscoveryQuery)
@dataclass
class ColdDiscoveryQueryHandler(HandlerProtocol):
    unit_of_work_factory: UnitOfWorkFactory
    media_response_assembler: MediaResponseAssembler

    async def handle(self, query: ColdDiscoveryQuery) -> list[MediaResult]:
        async with self.unit_of_work_factory.create() as uow:
            avg_score = select(func.avg(MediaSignals.popularity_score)).scalar_subquery()

            stmt = (
                select(Media)
                .join(MediaSignals, Media.id == MediaSignals.media_id)
                .where(
                    Media.is_trashed.is_(False),
                    Media.deleted_at.is_(None),
                    MediaSignals.popularity_score <= avg_score
                )
                .order_by(MediaSignals.explore_seq.asc())
                .limit(query.limit)
                .options(
                    selectinload(Media.tags),
                    selectinload(Media.groups),
                    joinedload(Media.image),
                    joinedload(Media.video)
                )
            )

            result = await uow.session.execute(stmt)
            items = result.scalars().unique().all()

            if not items:
                return []

            # 2. 消耗冷门进度
            media_ids = [m.id for m in items]
            await uow.session.execute(
                update(MediaSignals)
                .where(MediaSignals.media_id.in_(media_ids))
                .values(explore_seq=MediaSignals.explore_seq + 1.0, last_served_at=func.now())
            )
            await uow.session.commit()

            items_ = await self.media_response_assembler.to_media_response(items=items)

            return items_


@register_query_handler(GlobalRandomMediaQuery)
@dataclass
class GlobalRandomMediaQueryHandler(HandlerProtocol):
    unit_of_work_factory: UnitOfWorkFactory
    media_response_assembler: MediaResponseAssembler

    async def handle(self, query: GlobalRandomMediaQuery) -> list[MediaResult]:
        async with self.unit_of_work_factory.create() as uow:
            stmt = (
                select(Media)
                .join(MediaSignals, Media.id == MediaSignals.media_id)
                .where(
                    Media.is_trashed.is_(False),
                    Media.deleted_at.is_(None),
                )
            )
            if query.media_types:
                stmt = stmt.where(MediaSignals.media_type.in_(query.media_types))
            stmt = (
                stmt
                .order_by(MediaSignals.shuffle_seq.asc())
                .limit(query.limit)
                .options(
                    selectinload(Media.tags),
                    selectinload(Media.groups),
                    joinedload(Media.image),
                    joinedload(Media.video)
                )
            )

            result = await uow.session.execute(stmt)
            items = result.scalars().unique().all()

            if items:
                # 2. 消耗进度：+1.0
                media_ids = [m.id for m in items]
                await uow.session.execute(
                    update(MediaSignals)
                    .where(MediaSignals.media_id.in_(media_ids))
                    .values(shuffle_seq=MediaSignals.shuffle_seq + 1.0)
                )
                await uow.session.commit()

            return await self.media_response_assembler.to_media_response(items=items)


@register_query_handler(HotTopMediaQuery)
@dataclass
class HotTopMediaQueryHandler(HandlerProtocol):
    unit_of_work_factory: UnitOfWorkFactory
    media_response_assembler: MediaResponseAssembler

    async def handle(self, query: HotTopMediaQuery) -> list[MediaResult]:
        async with self.unit_of_work_factory.create() as uow:

            stmt = (
                select(Media)
                .join(MediaSignals, Media.id == MediaSignals.media_id)
                .where(
                    Media.is_trashed.is_(False),
                    Media.deleted_at.is_(None),
                )
            )
            if query.media_types:
                stmt = stmt.where(MediaSignals.media_type.in_(query.media_types))
            stmt = (
                stmt
                .order_by(
                    MediaSignals.popularity_score.desc(),
                    MediaSignals.updated_at.desc()
                )
                .limit(query.limit)
                .options(
                    selectinload(Media.tags),
                    selectinload(Media.groups),
                    joinedload(Media.image),
                    joinedload(Media.video)
                )
            )

            result = await uow.session.execute(stmt)
            items = result.scalars().unique().all()

            return await self.media_response_assembler.to_media_response(items=items)
