import { useCallback } from "react";
import { useParams } from "react-router-dom";
import type { MediaListResponse, MediaRequest } from "@/api/petstore.ts";
import { type Pagination, queryMedias } from "@/api/petstore.ts";

export function useFetchMediaList() {
  const { tagId } = useParams() as { tagId: string };

  return useCallback(
    (pager: Pagination) => {
      const queryParams: MediaRequest = {
        pager: pager,
        tags: [tagId],
      };
      return queryMedias(queryParams) as unknown as Promise<MediaListResponse>;
    },
    [tagId],
  );
}
