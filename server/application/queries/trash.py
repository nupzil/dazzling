from dataclasses import dataclass

from core import register_query_handler, HandlerProtocol
from application.contracts.queries import TrashMediaQuery
from infrastructure.persistence.models import Media
from application.contracts.results import MediaListResult
from application.assembler import MediaResponseAssembler
from infrastructure.persistence.unit_of_work import UnitOfWorkFactory
from application.queries.base.base_media_query import BaseMediaQueryService
from application.queries.base.media_query_builder import BaseMediaQuery, MediaQueryBuilder


@register_query_handler(TrashMediaQuery)
@dataclass
class TrashMediasQueryHandler(BaseMediaQueryService, HandlerProtocol):
    unit_of_work_factory: UnitOfWorkFactory
    media_response_assembler: MediaResponseAssembler

    async def handle(self, query: TrashMediaQuery) -> MediaListResult:
        async with self.unit_of_work_factory.create() as uow:
            builder = MediaQueryBuilder(
                is_trashed=True,
                select_extra_fields="m.trashed_at",
                order_by_clause=f"m.trashed_at DESC",
                query=BaseMediaQuery(
                    pager=query.pager,
                    tags=[],
                    groups=[],
                    type=[],
                    created_after=None,
                    created_before=None,
                    # 排序字段涉及到的表名（生成 join 语句用的）
                    sort_involved_tables=[Media.__tablename__],
                    # 特定与 images 的
                    image_resolution_level=[],
                    # 特定与 videos 的
                    video_resolution_level=[],
                ),
            )
            count_sql, list_sql, query_params = builder.build()

            items, total = await self._get_media_list_response(
                uow.session,
                list_sql=list_sql,
                count_sql=count_sql,
                params=query_params,
            )
            return MediaListResult.from_list(items=items, total=total, pager=query.pager)
