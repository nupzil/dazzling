import {
  type ImageMediaRequest,
  ImageMediaSortField,
  type MediaListResponse,
  type Pagination,
  queryImages,
  ResolutionLevel,
  SortOrder,
} from "@/api/petstore.ts";
import type { ListQuery } from "@/features/list/store.ts";
import type { EntityRef } from "@/global";

export interface ImageListQuery extends ListQuery {
  tags: string[];
  resolutions: ResolutionLevel[];
  orderBy: {
    direction: SortOrder;
    field: ImageMediaSortField;
  };
}

export const ImageListQueryOrderFieldOptions: EntityRef[] = [
  { id: ImageMediaSortField.file_size, name: "文件大小" },
  { id: ImageMediaSortField.created_at, name: "入库时间" },
  { id: ImageMediaSortField.width, name: "分辨率" },
];

export const defaultImageListSortDirections: Record<ImageMediaSortField, SortOrder> = {
  file_size: "ASC",
  created_at: "DESC",
  width: "DESC",
};

export function parseQueryFromUrlSearchParams(params: URLSearchParams): [ImageListQuery, { page: number }] {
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
  let orderBy_ = params.get("order-by") as ImageMediaSortField;

  // 如果 orderBy_ 不存在或者无效，则使用默认值
  if (ImageListQueryOrderFieldOptions.some((option) => option.id === orderBy_)) {
    if (!Object.values(SortOrder).includes(orderDirection_?.trim() as SortOrder)) {
      orderDirection_ = defaultImageListSortDirections[orderBy_];
    }
  } else {
    orderBy_ = ImageMediaSortField.created_at;
    orderDirection_ = defaultImageListSortDirections[orderBy_];
  }

  const orderBy: ImageListQuery["orderBy"] = {
    field: orderBy_,
    direction: orderDirection_,
  };

  const pager = {
    page: parsePositiveInt(params.get("page")) || 1,
  };

  return [{ tags, resolutions, orderBy }, pager];
}

export function formatQueryAsUrlSearchParams(pager: Required<Pagination>, query: ImageListQuery): URLSearchParams {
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

export function fetchImageList(pager: Required<Pagination>, query: ImageListQuery) {
  const queryParams: ImageMediaRequest = {
    pager: pager,
    resolution: query.resolutions,
    tags: query.tags.map((val) => val.toString()),
    sort: {
      field: query.orderBy.field,
      order: query.orderBy.direction,
    },
  };
  return queryImages(queryParams) as unknown as Promise<MediaListResponse>;
}
