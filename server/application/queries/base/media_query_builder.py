from datetime import datetime
from dataclasses import dataclass
from typing import Any, Optional, Dict, List

from application.contracts.common import Pager
from shared.enums import MediaType, ResolutionLevel
from shared.exceptions import InvalidArgumentError
from infrastructure.persistence.models import Image, Video, Media


@dataclass
class MediaQueryTemplateParams:
    only_count: bool
    is_trashed: bool
    is_favorite: Optional[bool]
    # 存在过滤条件或者排序字段就需要 join
    join_image: bool
    join_video: bool
    # 必须存在过滤条件 count 才需要 join
    count_join_image: bool
    count_join_video: bool
    # 子表的特殊过滤，其实这个一个 has_image_filter or has_video_filter 然后模板化就行了，但是 cte 上也需要给默认值
    filter_by_image_resolution: bool
    filter_by_video_resolution: bool
    # 主表上的过滤条件
    filter_by_tags: bool
    filter_by_groups: bool
    filter_by_min_created_at: bool
    filter_by_max_created_at: bool
    filter_by_types: bool
    # 字符串插值
    limit: int
    offset: int
    order_by_clause: Optional[str]
    select_extra_fields: Optional[str]


# 包含所有的媒体查询选项包含特定与 image 或 video
@dataclass
class BaseMediaQuery:
    pager: Pager
    tags: List[int]
    groups: List[int]
    type: List[MediaType]
    created_after: Optional[datetime]
    created_before: Optional[datetime]
    # 排序字段涉及到的表名（生成 join 语句用的）
    sort_involved_tables: List[str]
    # 特定与 images 的
    image_resolution_level: List[ResolutionLevel]
    # 特定与 videos 的
    video_resolution_level: List[ResolutionLevel]


class MediaQueryBuilder:
    def __init__(
        self,
        *,
        is_trashed: bool,
        query: BaseMediaQuery,
        is_favorite: Optional[bool] = None,
        order_by_clause: Optional[str] = None,
        select_extra_fields: Optional[str] = None,
    ):
        self.query = query
        self.is_trashed = is_trashed
        self.is_favorite = is_favorite
        self.order_by_clause = order_by_clause
        self.select_extra_fields = select_extra_fields

    def _compose_template_context(self, only_count: bool) -> MediaQueryTemplateParams:
        query = self.query

        has_image_filter = False
        has_video_filter = False
        is_enable_image_join = False
        is_enable_video_join = False

        # 一系列的 image 专属过滤 注意 resolution video 也存在
        if query.image_resolution_level:
            has_image_filter = True

        if query.video_resolution_level:
            has_video_filter = True

        # 目前还不支持跨表的排序字段
        if len(query.sort_involved_tables) > 2:
            raise NotImplementedError

        if query.type and len(query.type) == 1:
            if query.type[0] == MediaType.IMAGE:
                # 判断 image 专属过滤条件 或 image 排序字段是否启用
                if has_image_filter or Image.__tablename__ in query.sort_involved_tables:
                    is_enable_image_join = True

            elif query.type[0] == MediaType.VIDEO:
                # 判断 video 专属过滤条件 或 video 排序字段是否启用
                if has_video_filter or Video.__tablename__ in query.sort_involved_tables:
                    is_enable_video_join = True
        else:
            if Media.__tablename__ not in query.sort_involved_tables:
                raise InvalidArgumentError("参数错误：非法的排序字段")

            if has_image_filter or has_video_filter:
                raise InvalidArgumentError("参数错误: 非常的过滤字段")

        return MediaQueryTemplateParams(
            only_count=only_count,
            is_trashed=self.is_trashed,
            is_favorite=self.is_favorite,
            # 存在过滤条件或者排序字段就需要 join
            join_image=is_enable_image_join,
            join_video=is_enable_video_join,
            # 必须存在过滤条件 count 才需要 join
            count_join_image=has_image_filter and is_enable_image_join,
            count_join_video=has_video_filter and is_enable_video_join,
            # 子表的特殊过滤，其实这个一个 has_image_filter or has_video_filter 然后模板化就行了，但是 cte 上也需要给默认值
            filter_by_image_resolution=bool(query.image_resolution_level),
            filter_by_video_resolution=bool(query.video_resolution_level),
            # 主表上的过滤条件
            filter_by_tags=bool(query.tags),
            filter_by_groups=bool(query.groups),
            filter_by_min_created_at=query.created_after is not None,
            filter_by_max_created_at=query.created_before is not None,
            filter_by_types=bool(query.type),
            # 字符串插值
            limit=query.pager.get_limit(),
            offset=query.pager.get_offset(),
            order_by_clause=self.order_by_clause or None,
            select_extra_fields=self.select_extra_fields or None,
        )

    def _build_sql(self, p: MediaQueryTemplateParams) -> str:

        select_clause = f", {p.select_extra_fields}" if p.select_extra_fields and p.order_by_clause else ""

        join_clause = ""
        if p.only_count:
            if p.count_join_image:
                join_clause += "INNER JOIN images img ON img.id = m.content_id\n"
            if p.count_join_video:
                join_clause += "INNER JOIN videos vid ON vid.id = m.content_id\n"
        else:
            if p.join_image:
                join_clause += "INNER JOIN images img ON img.id = m.content_id\n"
            if p.join_video:
                join_clause += "INNER JOIN videos vid ON vid.id = m.content_id\n"

        order_clause = ""
        if not p.only_count:
            if p.order_by_clause:
                order_clause += f"ORDER BY {p.order_by_clause}, m.id\n"
            order_clause += f"OFFSET {p.offset}\nLIMIT {p.limit}"

        cte_clause = []
        filter_clause = [f'AND m.is_trashed IS {"TRUE" if p.is_trashed else "FALSE"}']

        if p.is_favorite is not None:
            filter_clause.append(f'AND m.is_favorite = {"TRUE" if p.is_favorite else "FALSE"}')

        if p.filter_by_types:
            cte_clause.append("CAST(:media_types AS TEXT[]) AS p_media_types,")
            filter_clause.append("AND m.type = ANY(p.p_media_types)")

        if p.filter_by_tags:
            cte_clause.append("CAST(:tag_ids AS BIGINT[]) AS p_tag_ids,")
            filter_clause.append(
                """
                AND (
                    SELECT COUNT(DISTINCT mt.tag_id)
                    FROM media_tags mt
                    WHERE mt.media_id = m.id AND mt.tag_id = ANY(p.p_tag_ids)
                ) = array_length(p.p_tag_ids, 1)
                """
            )

        if p.filter_by_groups:
            cte_clause.append("CAST(:group_ids AS BIGINT[]) AS p_group_ids,")
            filter_clause.append(
                """
                AND EXISTS (
                    SELECT 1 FROM media_groups mg
                    WHERE mg.media_id = m.id AND mg.group_id = ANY(p.p_group_ids)
                )
                """
            )

        if p.filter_by_min_created_at:
            cte_clause.append("CAST(:min_created_at AS TIMESTAMP) AS p_min_created_at,")
            filter_clause.append("AND m.created_at >= p.p_min_created_at")

        if p.filter_by_max_created_at:
            cte_clause.append("CAST(:max_created_at AS TIMESTAMP) AS p_max_created_at,")
            filter_clause.append("AND m.created_at <= p.p_max_created_at")

        if p.filter_by_image_resolution or p.filter_by_video_resolution:
            cte_clause.append("CAST(:resolution_level AS TEXT[]) AS p_resolution_level,")

        if p.filter_by_image_resolution:
            filter_clause.append("AND img.resolution_level = ANY(p.p_resolution_level)")

        if p.filter_by_video_resolution:
            filter_clause.append("AND vid.resolution_level = ANY(p.p_resolution_level)")

        cte = "        \n".join(cte_clause)
        where_clause = "    \n".join(filter_clause)

        sql_text = f"""
        WITH params AS (
            SELECT
                {cte}
                TRUE AS p_
        )
        SELECT {'COUNT(DISTINCT m.id)' if p.only_count else f'DISTINCT m.id {select_clause}'}
        FROM medias m
        JOIN params p ON TRUE
        {join_clause}
        WHERE 1=1
            AND m.deleted_at IS NULL
            {where_clause}
        {order_clause}
        """
        return sql_text

    def build(self) -> tuple[str, str, Dict[str, Any]]:
        sql_exec_params = {
            "tag_ids": self.query.tags or None,
            "group_ids": self.query.groups or None,
            "resolution_level": self.query.image_resolution_level or self.query.video_resolution_level or None,
            "min_created_at": self.query.created_after or None,
            "max_created_at": self.query.created_before or None,
            "media_types": [t.value for t in self.query.type] if self.query.type else None,
            "limit": self.query.pager.get_limit(),
            "offset": self.query.pager.get_offset(),
        }
        c1 = self._compose_template_context(only_count=True)
        c2 = self._compose_template_context(only_count=False)
        return self._build_sql(p=c1), self._build_sql(p=c2), sql_exec_params
