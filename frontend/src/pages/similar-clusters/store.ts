import { useEffect } from "react";
import { create } from "zustand/react";
import { toastErrorIfNeeded } from "@/api/fetcher.ts";
import {
  getSimilarImageClusters,
  getSimilarVideoClusters,
  type MediaClusterResponse,
  MediaType,
  type PaginatedResponseMediaClusterResponse,
  type SimilarMethod,
} from "@/api/petstore.ts";
import { watchSettings } from "@/config/store.ts";
import { createRequestTracker } from "@/lib/version-tracker";

interface State {
  page: number;
  total: number;
  pageSize: number;
  isLoading: boolean;
  algo: SimilarMethod;
  mediaType: MediaType;
  clusters: MediaClusterResponse[];
}

interface Action {
  onAlgoChange(algo: SimilarMethod): Promise<void>;
  loadMore(): Promise<void>;
  onTypeChange(mediaType: MediaType): Promise<void>;
  useBootstrap(): void;
}

// 不再使用稀疏分页缓存器，而是只缓存最新数据，只在 needReload 时触发数据更新哦
export const useSimilarClustersStore = create<State & Action>()((set, get) => {
  let hasMore = true;
  const tracker = createRequestTracker();
  let config = watchSettings((newConfig) => {
    config = newConfig;
    set({ pageSize: config.pageSize });
  });

  async function fetchData(page: number) {
    try {
      if (!hasMore) return;
      const { algo, mediaType, pageSize } = get();
      const token = tracker.next();
      if (page === 1) {
        set({ isLoading: true });
      }
      const query = {
        page: page,
        method: algo,
        pageSize: pageSize,
      };
      const promise = (mediaType === MediaType.image
        ? getSimilarImageClusters(query)
        : getSimilarVideoClusters(query)) as unknown as Promise<PaginatedResponseMediaClusterResponse>;
      const resp = await promise.finally(token.loaded);
      if (!token.isLatest()) return;
      if (resp.items.length < pageSize && page > 1) {
        hasMore = false;
      }
      if (page === 1) {
        set({ clusters: resp.items, total: resp.totalItems });
      } else {
        set({ clusters: [...get().clusters, ...resp.items] });
      }
    } catch (e) {
      toastErrorIfNeeded(e);
    } finally {
      if (page === 1) {
        set({ isLoading: false });
      }
    }
  }

  return {
    page: 1,
    total: 0,
    clusters: [],
    isLoading: false,
    pageSize: config.pageSize,
    mediaType: MediaType.image,
    algo: config.defaultSimilarityAlgorithm,

    async onAlgoChange(algo: SimilarMethod) {
      hasMore = true;
      set({ algo: algo, page: 1 });
      await fetchData(1);
    },
    async onTypeChange(mediaType: MediaType) {
      hasMore = true;
      set({ mediaType: mediaType, page: 1 });
      await fetchData(1);
    },
    async loadMore() {
      const { page, isLoading } = get();
      // 第一页加载中阻止加载更多的触发
      if (isLoading) return;
      set({ page: page + 1 });
      await fetchData(page + 1);
    },
    useBootstrap() {
      useEffect(() => {
        hasMore = true;
        fetchData(1);
      }, []);
    },
  };
});
