from application.contracts.results import MediaListResult
from infrastructure.persistence.models import Media
from application.contracts.queries import FavoriteMediaQuery
from application.assembler import MediaResponseAssembler
from core import register_query_handler, HandlerProtocol
from infrastructure.persistence.unit_of_work import UnitOfWorkFactory
from application.queries.base.base_media_query import BaseMediaQueryService
from application.queries.base.media_query_builder import MediaQueryBuilder, BaseMediaQuery


@register_query_handler(FavoriteMediaQuery)
class FavoriteMediasQueryHandler(BaseMediaQueryService, HandlerProtocol):
    def __init__(
        self,
        *,
        unit_of_work_factory: UnitOfWorkFactory,
        media_response_assembler: MediaResponseAssembler,
    ):
        super().__init__(media_response_assembler)
        self.unit_of_work_factory = unit_of_work_factory
        self.media_response_assembler = media_response_assembler

    async def handle(self, query: FavoriteMediaQuery) -> MediaListResult:
        async with self.unit_of_work_factory.create() as uow:
            builder = MediaQueryBuilder(
                is_trashed=False,
                is_favorite=True,
                select_extra_fields="m.favorite_at",
                order_by_clause=f"m.favorite_at DESC",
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
