import {
  ImageMediaSortField,
  type MediaListResponse,
  type Pagination,
  queryVideos,
  ResolutionLevel,
  SortOrder,
  type VideoMediaRequest,
  VideoMediaSortField,
} from "@/api/petstore.ts";
import type { ListQuery } from "@/features/list/store.ts";
import type { EntityRef } from "@/global";
import { defaultImageListSortDirections } from "@/pages/images/store.ts";

export interface VideoListQuery extends ListQuery {
  tags: string[];
  resolutions: ResolutionLevel[];
  orderBy: {
    direction: SortOrder;
    field: VideoMediaSortField;
  };
}

export const VideoListQueryOrderFieldOptions: EntityRef[] = [
  { id: VideoMediaSortField.file_size, name: "文件大小" },
  { id: VideoMediaSortField.duration, name: "视频时长" },
  { id: VideoMediaSortField.created_at, name: "入库时间" },
  { id: VideoMediaSortField.width, name: "分辨率" },
];

export const defaultVideoListSortDirections: Record<VideoMediaSortField, SortOrder> = {
  duration: "ASC",
  file_size: "ASC",
  created_at: "DESC",
  width: "DESC",
};

export function parseQueryFromUrlSearchParams(params: URLSearchParams): [VideoListQuery, { page: number }] {
  const validResolutionOptions = Object.values(ResolutionLevel);
  const parsePositiveInt = (str: string | null): number | undefined => {
    const num = Number(str);
    return Number.isInteger(num) && num > 0 ? num : undefined;
  };

  const tags = (params.get("tags")?.split(",") || [])
    .map((res) => res.trim())
    .filter((val) => !!parsePositiveInt(val))
    .map((val) => val.toString());

  const resolutions = (params.get("resolutions")?.split(",") || [])
    .filter(Boolean)
    .map((res) => res.trim())
    .filter((resolution) => validResolutionOptions.includes(resolution as ResolutionLevel)) as ResolutionLevel[];

  let orderDirection_ = params.get("order-direction") as SortOrder;
  let orderBy_ = params.get("order-by") as VideoMediaSortField;

  // 如果 orderBy_ 不存在或者无效，则使用默认值
  if (VideoListQueryOrderFieldOptions.some((option) => option.id === orderBy_)) {
    if (!Object.values(SortOrder).includes(orderDirection_?.trim() as SortOrder)) {
      orderDirection_ = defaultVideoListSortDirections[orderBy_];
    }
  } else {
    orderBy_ = VideoMediaSortField.created_at;
    orderDirection_ = defaultVideoListSortDirections[orderBy_];
  }

  const orderBy: VideoListQuery["orderBy"] = {
    field: orderBy_,
    direction: orderDirection_,
  };

  const pager = {
    page: parsePositiveInt(params.get("page")) || 1,
  };

  return [{ tags, resolutions, orderBy }, pager];
}

export function formatQueryAsUrlSearchParams(pager: Required<Pagination>, query: VideoListQuery): URLSearchParams {
  const params = new URLSearchParams();
  // 默认参数不序列化到 URL
  // pageSize 不是用户可修改的，不放在 URL
  if (pager.page > 1) {
    params.set("page", pager.page.toString());
  }
  if (query.tags.length) {
    params.set("tags", query.tags.join(","));
  }
  if (query.resolutions.length) {
    params.set("resolutions", query.resolutions.join(","));
  }
  if (query.orderBy) {
    // 默认参数不序列化到 URL
    if (
      query.orderBy.field !== ImageMediaSortField.created_at ||
      query.orderBy.direction !== defaultImageListSortDirections[query.orderBy.field]
    ) {
      params.set("order-by", query.orderBy.field);
      params.set("order-direction", query.orderBy.direction);
    }
  }
  return params;
}

export function fetchVideoList(pager: Pagination, query: VideoListQuery) {
  const queryParams: VideoMediaRequest = {
    pager: pager,
    tags: query.tags.map((val) => val.toString()),
    resolution: query.resolutions,
    sort: {
      field: query.orderBy.field,
      order: query.orderBy.direction,
    },
  };
  return queryVideos(queryParams) as unknown as Promise<MediaListResponse>;
}
