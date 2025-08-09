import { useEffect } from "react";
import { create } from "zustand/react";
import { toastErrorIfNeeded } from "@/api/fetcher.ts";
import {
  getMediaDetails,
  getSimilarMedias,
  type ListResponseSimilarityImageResponse,
  type SimilarityImageResponse,
  type SimilarityVideoResponse,
} from "@/api/petstore.ts";
import { watchSettings } from "@/config/store.ts";
import type { MediaResponse } from "@/global";
import { createRequestTracker } from "@/lib/version-tracker";

interface MediaDetailState {
  detail: MediaResponse | null;
  similarityList: SimilarityImageResponse[] | SimilarityVideoResponse[];
}

interface MediaDetailAction {
  // useEffect 的包装
  useBootstrap(mediaId: string): void;
  // 页面数据预加载
  preload(detail: MediaResponse): void;
  // 刷新页面数据
  reload(): void;
}

export const useMediaDetailStore = create<MediaDetailState & MediaDetailAction>()((set, get) => {
  const tracker = createRequestTracker();
  let config = watchSettings((newConfig) => {
    config = newConfig;
  });

  async function fetchDetailData(mediaId: string) {
    try {
      const token = tracker.next(true);
      const [detail, similar] = (await Promise.all([
        getMediaDetails(mediaId as unknown as number),
        getSimilarMedias({ topK: 10, method: config.defaultSimilarityAlgorithm, id: mediaId }),
      ]).finally(token.loaded)) as unknown as [MediaResponse, ListResponseSimilarityImageResponse];
      if (!token.isLatest()) return;
      set({ detail, similarityList: similar.items });
    } catch (err) {
      toastErrorIfNeeded(err);
    }
  }

  return {
    detail: null,
    similarityList: [],
    async preload(detail: MediaResponse) {
      set({ detail: detail, similarityList: [] });
    },
    async reload() {
      await fetchDetailData(get().detail!.id as string);
    },
    useBootstrap(mediaId: string) {
      useEffect(() => {
        window.scrollTo({ top: 0, behavior: "smooth" });
        fetchDetailData(mediaId);
      }, [mediaId]);
    },
  };
});
