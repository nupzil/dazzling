from dataclasses import dataclass
from textwrap import dedent
from sqlalchemy import select, tuple_
from sqlalchemy.orm import selectinload
from typing import cast

from application.contracts.queries.core import MediaDetailQuery
from application.contracts.queries.media import UntaggedMediaQuery
from application.contracts.results.media import CursorMediaListResult
from shared.enums import MediaType
from core import register_query_handler, HandlerProtocol
from application.assembler import MediaResponseAssembler
from infrastructure.persistence.helper import transform_sql_for_count
from infrastructure.persistence.unit_of_work import UnitOfWorkFactory
from application.queries.base.base_media_query import BaseMediaQueryService
from application.queries.utils.resolve_order_field import resolve_order_field
from application.queries.base.media_query_builder import MediaQueryBuilder, BaseMediaQuery
from infrastructure.persistence.models import Media, MediaTagAssociation, Tag, Video, Image
from application.contracts.queries import MediaTagQuery, MediaQuery, GroupMediaQuery, ImageMediaQuery, VideoMediaQuery
from application.contracts.results import (
    MediaListResult,
    ImageMediaListResult,
    VideoMediaListResult,
    TagResult,
    TagListResult,
    MediaResult,
)
from shared.exceptions import NotFoundError


@register_query_handler(MediaQuery)
@dataclass
class MediaListQueryHandler(BaseMediaQueryService, HandlerProtocol):
    unit_of_work_factory: UnitOfWorkFactory
    media_response_assembler: MediaResponseAssembler

    async def handle(self, query: MediaQuery) -> MediaListResult:
        async with self.unit_of_work_factory.create() as uow:
            order_field = f"m.{query.sort.field.value}"
            builder = MediaQueryBuilder(
                is_trashed=False,
                select_extra_fields=order_field,
                order_by_clause=f"{order_field} {query.sort.order.value}",
                query=BaseMediaQuery(
                    pager=query.pager,
                    tags=query.tags,
                    groups=query.groups,
                    type=query.type,
                    created_after=query.created_after,
                    created_before=query.created_before,
                    # 排序字段涉及到的表名（生成 join 语句用的）
                    sort_involved_tables=[query.sort.field.get_sort_table_name()],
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


@register_query_handler(MediaDetailQuery)
@dataclass
class MediaDetailQueryHandler(BaseMediaQueryService, HandlerProtocol):
    unit_of_work_factory: UnitOfWorkFactory
    media_response_assembler: MediaResponseAssembler

    async def handle(self, query: MediaDetailQuery) -> MediaResult:
        async with self.unit_of_work_factory.create() as uow:
            options = [
                selectinload(Media.tags),
                selectinload(Media.groups),
                selectinload(Media.image),
                selectinload(Media.video),
            ]

            stmt = select(Media).options(*options)

            stmt = stmt.where(Media.id == query.media_id)

            data = (await uow.session.execute(stmt)).scalar_one_or_none()
            if data is None:
                raise NotFoundError(f"找不到指定的媒体 {query.media_id}")

            _list = await self.media_response_assembler.to_media_response(items=[data])

            return cast(MediaResult, _list[0])


@register_query_handler(ImageMediaQuery)
@dataclass
class ImageMediaListQueryHandler(BaseMediaQueryService, HandlerProtocol):
    unit_of_work_factory: UnitOfWorkFactory
    media_response_assembler: MediaResponseAssembler

    async def handle(self, query: ImageMediaQuery) -> ImageMediaListResult:
        async with self.unit_of_work_factory.create() as uow:
            order_field = resolve_order_field(
                query.sort.field,
                table_alias_map={
                    Media.__tablename__: "m",
                    Image.__tablename__: "img",
                },
            )

            builder = MediaQueryBuilder(
                is_trashed=False,
                select_extra_fields=order_field,
                order_by_clause=f"{order_field} {query.sort.order.value}",
                query=BaseMediaQuery(
                    pager=query.pager,
                    tags=query.tags,
                    groups=query.groups,
                    type=[MediaType.IMAGE],
                    created_after=query.created_after,
                    created_before=query.created_before,
                    # 排序字段涉及到的表名（生成 join 语句用的）
                    sort_involved_tables=[query.sort.field.get_sort_table_name()],
                    # 特定与 images 的
                    image_resolution_level=query.resolution,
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
            return ImageMediaListResult.from_list(items=items, total=total, pager=query.pager)


@register_query_handler(VideoMediaQuery)
@dataclass
class VideoMediaListQueryHandler(BaseMediaQueryService, HandlerProtocol):
    unit_of_work_factory: UnitOfWorkFactory
    media_response_assembler: MediaResponseAssembler

    async def handle(self, query: VideoMediaQuery) -> VideoMediaListResult:
        async with self.unit_of_work_factory.create() as uow:
            order_field = resolve_order_field(
                query.sort.field,
                table_alias_map={
                    Media.__tablename__: "m",
                    Video.__tablename__: "vid",
                },
            )
            builder = MediaQueryBuilder(
                is_trashed=False,
                select_extra_fields=order_field,
                order_by_clause=f"{order_field} {query.sort.order.value}",
                query=BaseMediaQuery(
                    pager=query.pager,
                    tags=query.tags,
                    groups=query.groups,
                    type=[MediaType.VIDEO],
                    created_after=query.created_after,
                    created_before=query.created_before,
                    # 排序字段涉及到的表名（生成 join 语句用的）
                    sort_involved_tables=[query.sort.field.get_sort_table_name()],
                    # 特定与 images 的
                    image_resolution_level=[],
                    # 特定与 videos 的
                    video_resolution_level=query.resolution,
                ),
            )
            count_sql, list_sql, query_params = builder.build()

            items, total = await self._get_media_list_response(
                uow.session,
                list_sql=list_sql,
                count_sql=count_sql,
                params=query_params,
            )
            return VideoMediaListResult.from_list(items=items, total=total, pager=query.pager)


@register_query_handler(MediaTagQuery)
@dataclass
class MediaTagsQueryHandler(HandlerProtocol):
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, query: MediaTagQuery) -> TagListResult:
        async with self.unit_of_work_factory.create() as uow:
            stmt = (
                select(Tag)
                .join(MediaTagAssociation, Tag.id == MediaTagAssociation.tag_id)
                .join(Media, Media.id == MediaTagAssociation.media_id)
                .where(Media.id == query.media_id)
            )
            result = await uow.session.execute(stmt)
            tag_list = [TagResult.from_model(model) for model in result.scalars().all()]
            return TagListResult.from_list(tag_list)


@register_query_handler(GroupMediaQuery)
@dataclass
class GroupMediasQueryHandler(BaseMediaQueryService, HandlerProtocol):
    unit_of_work_factory: UnitOfWorkFactory
    media_response_assembler: MediaResponseAssembler

    async def handle(self, query: GroupMediaQuery) -> MediaListResult:
        async with self.unit_of_work_factory.create() as uow:
            list_sql = dedent(
                f"""
                    WITH params AS (
                        SELECT
                            CAST(:tag_ids AS BIGINT[]) AS p_tag_ids,
                            CAST(:group_id AS BIGINT) AS p_group_id,
                            CAST(:media_types AS TEXT[]) AS p_media_types,
                            CAST(:min_created_at AS TIMESTAMP) AS p_min_created_at,
                            CAST(:max_created_at AS TIMESTAMP) AS p_max_created_at
                    )
                    SELECT DISTINCT m.id, mg.position, mg.media_id
                    FROM medias m
                    JOIN params p ON TRUE
                    INNER JOIN media_groups mg on m.id = mg.media_id
                    WHERE
                        mg.group_id = p.p_group_id
                        AND m.is_trashed = FALSE
                        AND (p.p_media_types IS NULL OR m.type = ANY(p.p_media_types))
                        AND (
                            p.p_tag_ids IS NULL OR array_length(p.p_tag_ids, 1) = 0 OR (
                                SELECT COUNT(DISTINCT mt.tag_id)
                                FROM media_tags mt
                                WHERE mt.media_id = m.id AND mt.tag_id = ANY(p.p_tag_ids)
                            ) = array_length(p.p_tag_ids, 1)
                        )
                        AND (p.p_min_created_at IS NULL OR m.created_at >= p.p_min_created_at)
                        AND (p.p_max_created_at IS NULL OR m.created_at <= p.p_max_created_at)
                    ORDER BY mg.position DESC
                    OFFSET :offset
                    LIMIT :limit
                    """
            )
        count_sql = transform_sql_for_count(original_sql=list_sql, new_select_clause="COUNT(DISTINCT m.id)")
        items, total = await self._get_media_list_response(
            uow.session,
            list_sql=list_sql,
            count_sql=count_sql,
            params={
                "group_id": query.group_id,
                "tag_ids": query.tags or None,
                "min_created_at": query.created_after or None,
                "max_created_at": query.created_before or None,
                "media_types": [t.value for t in query.type] if query.type else None,
                "limit": query.pager.get_limit(),
                "offset": query.pager.get_offset(),
            },
        )
        return MediaListResult.from_list(items=items, total=total, pager=query.pager)


@register_query_handler(UntaggedMediaQuery)
@dataclass
class UntaggedMediaQueryHandler(BaseMediaQueryService, HandlerProtocol):
    unit_of_work_factory: UnitOfWorkFactory
    media_response_assembler: MediaResponseAssembler

    async def handle(self, query: UntaggedMediaQuery) -> CursorMediaListResult:
        async with self.unit_of_work_factory.create() as uow:
            list_sql = dedent(
                f"""
                SELECT m.id
                FROM medias m
                LEFT JOIN media_tags mt ON mt.media_id = m.id
                WHERE 1=1
                    AND mt.media_id IS NULL
                    AND m.id > CAST(:last_id AS BIGINT)
                ORDER BY m.id
                LIMIT {query.limit}
                """
            )
            count_sql = transform_sql_for_count(original_sql=list_sql, new_select_clause="COUNT(DISTINCT m.id)")
            items, total = await self._get_media_list_response(
                uow.session,
                list_sql=list_sql,
                count_sql=count_sql,
                params={"last_id": query.last_id or 0},
            )
            next_last_id = items[-1].id if items else None
            return CursorMediaListResult(total=total, next_cursor=str(next_last_id), items=items)
