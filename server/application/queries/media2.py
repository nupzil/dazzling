import base64
import datetime
import json
from dataclasses import dataclass
from typing import Any

from sqlalchemy import tuple_, func, BigInteger, or_, desc, asc, and_, text, select
from sqlalchemy.orm import selectinload, joinedload

from application.assembler import MediaResponseAssembler
from application.contracts.queries.media2 import MediaListScene, ListMediaRequest, TimelineRequest
from application.contracts.results.media import CursorMediaListResult, TimelineResult
from core import HandlerProtocol
from infrastructure.framework.decorators.decorator import register_query_handler
from infrastructure.persistence.models import Media, Tag, Group, MediaGroupAssociation
from infrastructure.persistence.unit_of_work import UnitOfWorkFactory
from shared.cursor import CursorSerializer, CursorField


@register_query_handler(TimelineRequest)
@dataclass
class MediaTimelineQueryHandler(HandlerProtocol):
    unit_of_work_factory: UnitOfWorkFactory
    media_response_assembler: MediaResponseAssembler

    # -------------------------
    # 1. 规范请求参数
    # -------------------------
    def _prepare_request(self, query: TimelineRequest) -> TimelineRequest:
        if query.scene == MediaListScene.GROUP:
            if len(query.filter.group_ids) > 1:
                query.filter.group_ids = [query.filter.group_ids[0]]

        if query.scene == MediaListScene.TAG:
            if len(query.filter.tag_ids) > 1:
                query.filter.tag_ids = [query.filter.tag_ids[0]]

        return query

    # -------------------------
    # 2. 是否需要 group join
    # -------------------------
    def _needs_group_join(self, query: TimelineRequest) -> bool:
        return query.scene == MediaListScene.GROUP

    # -------------------------
    # 3. 应用 group join（带过滤条件）
    # -------------------------
    def _apply_group_join(self, stmt, query: TimelineRequest):
        if not query.filter.group_ids:
            return stmt

        return stmt.join(
            MediaGroupAssociation,
            and_(
                MediaGroupAssociation.media_id == Media.id,
                MediaGroupAssociation.group_id.in_(query.filter.group_ids),
            )
        )

    async def handle(self, request: TimelineRequest) -> list[TimelineResult]:
        async with self.unit_of_work_factory.create() as uow:
            query = self._prepare_request(request)

            # -------------------------
            # 1. 获取时间列（关键：按 scene 切换）
            # -------------------------
            base_col = query.get_group_by_column()

            # -------------------------
            # 2. 时间截断
            # -------------------------
            trunc_part = "day" if query.precision == "DAY" else "month"

            start_date = func.date_trunc(trunc_part, base_col)

            end_date = (
                start_date
                + text(f"interval '1 {trunc_part}'")
                - text("interval '1 microsecond'")
            )

            # -------------------------
            # 3. 输出列
            # -------------------------
            start_ts = (
                (func.extract("epoch", start_date) * 1000)
                .cast(BigInteger)
                .label("start_ts")
            )

            end_ts = (
                (func.extract("epoch", end_date) * 1000)
                .cast(BigInteger)
                .label("end_ts")
            )

            date_format = "YYYY-MM-DD" if query.precision == "DAY" else "YYYY-MM"
            date_str = func.to_char(start_date, date_format).label("date_str")

            # ⚠️ GROUP 场景要 distinct
            if self._needs_group_join(query):
                count = func.count(func.distinct(Media.id)).label("count")
            else:
                count = func.count(Media.id).label("count")

            # -------------------------
            # 4. 构建基础查询
            # -------------------------
            stmt = select(date_str, start_ts, end_ts, count)

            # 基础状态
            if query.scene == MediaListScene.TRASH:
                stmt = stmt.where(Media.is_trashed.is_(True))
            else:
                stmt = stmt.where(Media.is_trashed.is_(False))

            stmt = stmt.where(Media.deleted_at.is_(None))

            if query.scene == MediaListScene.FAVORITE:
                stmt = stmt.where(Media.is_favorite.is_(True))

            # -------------------------
            # 5. Filter
            # -------------------------
            f = query.filter

            # hasOccurred = query.scene in [MediaListScene.GROUP, MediaListScene.TRASH, MediaListScene.FAVORITE]
            # 时间范围（必须）
            # if (f.occurred_after or f.occurred_before) and hasOccurred:
            #     if f.created_after:
            #         stmt = stmt.where(base_col >= f.created_after)
            #
            #     if f.created_before:
            #         stmt = stmt.where(base_col <= f.created_before)
            # else:
            if f.created_after:
                stmt = stmt.where(base_col >= f.created_after)

            if f.created_before:
                stmt = stmt.where(base_col <= f.created_before)

            # tag
            if f.tag_ids:
                stmt = stmt.where(Media.tags.any(Tag.id.in_(f.tag_ids)))

            # group
            if f.group_ids:
                if self._needs_group_join(query):
                    stmt = self._apply_group_join(stmt, query)
                else:
                    stmt = stmt.where(Media.groups.any(Group.id.in_(f.group_ids)))

            # type
            if f.media_types:
                stmt = stmt.where(Media.type.in_(f.media_types))

            # keyword（建议与 list 保持一致）
            if f.keyword:
                term = f"%{f.keyword}%"
                conditions = [Media.description.ilike(term)]

                if query.scene != MediaListScene.TAG:
                    conditions.append(Media.tags.any(Tag.name.ilike(term)))

                if query.scene != MediaListScene.GROUP:
                    conditions.append(Media.groups.any(Group.name.ilike(term)))

                stmt = stmt.where(or_(*conditions))

            # -------------------------
            # 6. 分组 + 排序
            # -------------------------
            stmt = stmt.group_by(start_date).order_by(start_date.desc())

            # -------------------------
            # 7. 执行
            # -------------------------
            result = await uow.session.execute(stmt)
            rows = result.all()

            # -------------------------
            # 8. 组装
            # -------------------------
            buckets = [
                TimelineResult(
                    count=r.count,
                    date_str=r.date_str,
                    start_timestamp=r.start_ts,
                    end_timestamp=r.end_ts,
                )
                for r in rows
            ]

            # 伪代码：为每个 bucket 找第一张图作为封面
            # for bucket in buckets:
            #     cover_id = await uow.session.scalar(
            #         select(Media.id)
            #         .where(
            #             # 这里的过滤条件必须与 Timeline 保持完全一致
            #             Media.created_at.between(bucket.start_timestamp, bucket.end_timestamp),
            #             Media.is_trashed.is_(False)
            #         )
            #         .order_by(Media.created_at.desc())
            #         .limit(1)
            #     )
            #     bucket.cover_id = cover_id
            #
            return buckets


@register_query_handler(ListMediaRequest)
@dataclass
class MediaListQueryHandler(HandlerProtocol):
    unit_of_work_factory: UnitOfWorkFactory
    media_response_assembler: MediaResponseAssembler

    @classmethod
    def _build_base_stmt(cls, query: ListMediaRequest):
        # 基础状态过滤: 未被物理删除
        stmt = select(Media).where(Media.deleted_at.is_(None))

        # 根据 Scene 处理回收站/收藏夹
        if query.scene == MediaListScene.TRASH:
            stmt = stmt.where(Media.is_trashed.is_(True))
        else:
            stmt = stmt.where(Media.is_trashed.is_(False))

        if query.scene == MediaListScene.FAVORITE:
            stmt = stmt.where(Media.is_favorite.is_(True))

        # 通用过滤
        f = query.filter

        # 外面会视场景修改 group_ids 与 tag_ids 的值, 这里不用在意场景
        if f.tag_ids:
            stmt = stmt.where(Media.tags.any(Tag.id.in_(f.tag_ids)))

        if f.group_ids:
            stmt = stmt.where(Media.groups.any(Group.id.in_(f.group_ids)))

        if f.media_types:
            stmt = stmt.where(Media.type.in_(f.media_types))

        # 3. 模糊搜索逻辑
        if f.keyword:
            term = f"%{f.keyword}%"
            conditions = [Media.description.ilike(term)]

            # 只有不在对应场景时才去关联表搜，减少 JOIN 压力
            if query.scene != MediaListScene.TAG:
                conditions.append(Media.tags.any(Tag.name.ilike(term)))

            if query.scene != MediaListScene.GROUP:
                conditions.append(Media.groups.any(Group.name.ilike(term)))

            stmt = stmt.where(or_(*conditions))

        return stmt

    @classmethod
    def _prepare_request_value(cls, query: ListMediaRequest) -> ListMediaRequest:
        if query.scene == MediaListScene.GROUP:
            if len(query.filter.group_ids) > 1:
                query.filter.group_ids = [query.filter.group_ids[0]]

        if query.scene == MediaListScene.TAG:
            if len(query.filter.tag_ids) > 1:
                query.filter.tag_ids = [query.filter.tag_ids[0]]

        return query

    @classmethod
    def _needs_group_join(cls, query: ListMediaRequest, sort_col: Any) -> bool:
        return (
            query.scene == MediaListScene.GROUP and
            sort_col in (
                MediaGroupAssociation.position,
                MediaGroupAssociation.created_at,
            )
        )

    @classmethod
    def _apply_group_join(cls, stmt, query: ListMediaRequest):
        if not query.filter.group_ids:
            return stmt

        return stmt.join(
            MediaGroupAssociation,
            and_(
                MediaGroupAssociation.media_id == Media.id,
                # 这里正常来说只有一个 group_id
                MediaGroupAssociation.group_id.in_(query.filter.group_ids),
            )
        )

    @classmethod
    def _apply_cursor(cls, stmt, query: ListMediaRequest, sort_col: Any, is_desc: bool) -> Any:
        if not query.page_token:
            return stmt
        fields = CursorSerializer.decode(query.page_token)
        if not fields:
            return stmt
        cursor_data = {f.name: f.value for f in fields}

        last_at = cursor_data.get("sortAt")
        last_id = cursor_data.get("mediaId")
        if last_at is not None and last_id is not None:
            if is_desc:
                return stmt.where(tuple_(sort_col, Media.id) < (last_at, last_id))
            else:
                return stmt.where(tuple_(sort_col, Media.id) > (last_at, last_id))
        return stmt

    async def handle(self, request: ListMediaRequest) -> CursorMediaListResult:
        async with self.unit_of_work_factory.create() as uow:
            query = self._prepare_request_value(request)
            sort_col, is_desc = query.get_effective_sort()

            # -------------------------
            # base stmt（干净 WHERE）
            # -------------------------
            base_stmt = self._build_base_stmt(query)

            # -------------------------
            # count（无 JOIN / 无排序）
            # -------------------------
            count_stmt = base_stmt.with_only_columns(func.count(Media.id)).order_by(None)

            total_count = (await uow.session.execute(count_stmt)).scalar() or 0

            # -------------------------
            # data stmt（开始增强）
            # -------------------------
            data_stmt = base_stmt

            # JOIN（仅在需要时）
            if self._needs_group_join(query, sort_col):
                data_stmt = self._apply_group_join(data_stmt, query)

            # 把排序字段带出来（关键！）
            data_stmt = data_stmt.add_columns(sort_col)

            # cursor
            data_stmt = self._apply_cursor(data_stmt, query, sort_col, is_desc)

            # 排序
            order_func = desc if is_desc else asc
            data_stmt = data_stmt.order_by(order_func(sort_col), order_func(Media.id))

            # limit
            data_stmt = data_stmt.limit(query.page_size + 1)

            # eager load
            data_stmt = data_stmt.options(
                selectinload(Media.tags),
                selectinload(Media.groups),
                joinedload(Media.image),
                joinedload(Media.video)
            )

            # -------------------------
            # 执行
            # -------------------------
            result = await uow.session.execute(data_stmt)
            rows = result.unique().all()

            # rows: [(Media, sort_val), ...]

            items = []
            for i, row in enumerate(rows):
                if i < query.page_size:
                    items.append(row[0])

            # -------------------------
            # next token
            # -------------------------
            next_token = None

            if len(rows) > query.page_size:
                last_row = rows[query.page_size - 1]
                last_sort_value = last_row[1]
                last_media = last_row[0]

                next_token = CursorSerializer.encode([
                    CursorField(name="sortAt", value=last_sort_value),
                    CursorField(name="mediaId", value=last_media.id),
                ])

            items_ = await self.media_response_assembler.to_media_response(items=items)
            return CursorMediaListResult(
                items=items_,
                next_cursor=next_token,
                total=total_count,
            )
