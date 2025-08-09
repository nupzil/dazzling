import { getFavoriteMedia, type MediaListResponse, type Pagination } from "@/api/petstore.ts";

export function fetchFavoriteList(pager: Pagination) {
  return getFavoriteMedia(pager) as unknown as Promise<MediaListResponse>;
}
