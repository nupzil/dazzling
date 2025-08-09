import { useCallback } from "react";
import { useParams } from "react-router-dom";
import { getSimilarImageClusterById, type MediaListResponse, type Pagination } from "@/api/petstore.ts";

export function useFetchMediaList() {
  const { clusterId } = useParams() as { clusterId: string };

  return useCallback(
    (pager: Pagination) => {
      return getSimilarImageClusterById(clusterId as unknown as number, pager) as unknown as Promise<MediaListResponse>;
    },
    [clusterId],
  );
}
