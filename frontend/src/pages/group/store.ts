import { useCallback } from "react";
import { useParams } from "react-router-dom";
import { getMediaInGroup, type MediaListResponse, type Pagination } from "@/api/petstore.ts";

export function useFetchMediaList() {
  const { groupId } = useParams() as { groupId: string };

  return useCallback(
    (pager: Pagination) => {
      return getMediaInGroup(groupId as unknown as number, { pager }) as unknown as Promise<MediaListResponse>;
    },
    [groupId],
  );
}
