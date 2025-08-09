import { getTrashedMedia, type MediaListResponse, type Pagination } from "@/api/petstore.ts";

export function fetchTrashedMediaList(pager: Pagination) {
  return getTrashedMedia(pager) as unknown as Promise<MediaListResponse>;
}
