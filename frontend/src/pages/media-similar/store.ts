import { useEffect } from "react";
import { create } from "zustand/react";
import { toastErrorIfNeeded } from "@/api/fetcher.ts";
import {
  getMediaDetails,
  getSimilarMedias,
  type ListResponseSimilarityImageResponse,
  type SimilarityImageResponse,
  type SimilarityVideoResponse,
  type SimilarMethod,
} from "@/api/petstore.ts";
import { watchSettings } from "@/config/store.ts";
import type { MediaResponse } from "@/global.d.ts";
import { createRequestTracker } from "@/lib/version-tracker";

interface MediaSimilarListState {
  algorithm: SimilarMethod;
  detail: MediaResponse | null;
  pendingDeletionIds: string[];
  items: SimilarityImageResponse[] | SimilarityVideoResponse[];
  nextItems: SimilarityImageResponse[] | SimilarityVideoResponse[];
}

interface MediaSimilarListAction {
  preload(detail: MediaResponse): void;

  refresh(deletedIds?: string[]): Promise<void>;

  markAnimationComplete(mediaId: string): void;

  useBootstrap(mediaId: string, method?: SimilarMethod): void;
}

type State = MediaSimilarListState & MediaSimilarListAction;

export const useMediaSimilarListStore = create<State>()((set, get) => {
  let doApplyUpdateCount = 0;
  const tracker = createRequestTracker();

  let config = watchSettings((newConfig) => {
    config = newConfig;
  });

  async function fetchData(mediaId: string, method: SimilarMethod) {
    try {
      const token = tracker.next(true);
      const [detail, similar]: [MediaResponse, ListResponseSimilarityImageResponse] = (await Promise.all([
        getMediaDetails(mediaId as unknown as number),
        getSimilarMedias({ topK: config.similarityTopK, method: method, id: mediaId }),
      ]).finally(token.loaded)) as unknown as [MediaResponse, ListResponseSimilarityImageResponse];
      if (!token.isLatest()) return;
      set({ detail, items: similar.items });
    } catch (err) {
      toastErrorIfNeeded(err);
    }
  }

  // 切换搜索算法
  async function fetchSimilarList(doDeletedIds: string[] = []) {
    try {
      const { algorithm, detail } = get();
      // 不会一起调用，可以复用
      const token = tracker.next(true);
      const data = (await getSimilarMedias({
        id: detail!.id,
        topK: config.similarityTopK,
        method: algorithm,
      }).finally(token.loaded)) as unknown as ListResponseSimilarityImageResponse;
      if (!token.isLatest()) return;
      if (doDeletedIds.length > 0) {
        doApplyUpdateCount = doDeletedIds.length;
        set({ nextItems: data.items, pendingDeletionIds: doDeletedIds });
      } else {
        set({ items: data.items });
      }
    } catch (err) {
      toastErrorIfNeeded(err);
    }
  }

  return {
    items: [],
    detail: null,
    nextItems: [],
    pendingDeletionIds: [],
    algorithm: config.defaultSimilarityAlgorithm,

    async preload(detail: MediaResponse) {
      set({ detail: detail, items: [], algorithm: config.defaultSimilarityAlgorithm });
    },
    // 再复用 card 时不支持删除动画啊，没必要为了实现而不去复用或者给 card 增加 props 的这种操作把。
    // 但是内部是支持删除动画的逻辑的，这里就不传递参数了
    async refresh(_deletedIds?: string[]) {
      await fetchSimilarList();
    },
    markAnimationComplete(_mediaId: string) {
      doApplyUpdateCount--;
      const { nextItems } = get();
      if (doApplyUpdateCount === 0) {
        requestAnimationFrame(() => {
          set({ items: nextItems, nextItems: [], pendingDeletionIds: [] });
        });
      }
    },
    useBootstrap(mediaId: string, method: SimilarMethod) {
      useEffect(() => {
        const { detail, algorithm } = get();
        // 防止无效 URL 参数
        method = !["vgg", "resnet", "phash"].includes(method) ? config.defaultSimilarityAlgorithm : method;
        if (method !== algorithm) {
          set({ algorithm: method });
        }
        // 未来会支持上传文件查询，现在简单处理
        if (!mediaId) {
          set({ detail: null, items: [] });
          return;
        }
        // 如果 detail 存在则表示数据已经加载过了
        if (detail && detail.id === mediaId) {
          window.scrollTo({ top: 0, behavior: "smooth" });
          fetchSimilarList();
          return;
        }
        // 页面无预加载，初次数据加载
        fetchData(mediaId, method);
      }, [mediaId, method]);
    },
  };
});
