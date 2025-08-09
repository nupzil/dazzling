import { useEffect } from "react";
import { create } from "zustand/react";
import { toastErrorIfNeeded } from "@/api/fetcher.ts";
import {
  getMediaStatistics,
  getRandomImages,
  getRandomVideos,
  type ImageMediaResponse,
  type ListResponseImageMediaResponse,
  type ListResponseVideoMediaResponse,
  type MediaStatsResponse,
  MediaType,
  type VideoMediaResponse,
} from "@/api/petstore.ts";
import { EventNames, eventbus } from "@/config/events.ts";
import { watchSettings } from "@/config/store.ts";
import { createRequestTracker, withLoadingProgress } from "@/lib/version-tracker.ts";

interface DashboardState {
  stats: MediaStatsResponse;
  images: ImageMediaResponse[];
  videos: VideoMediaResponse[];

  refreshRandomMedia(mediaType: MediaType): Promise<void>;
  useBootstrap(): void;
}

export const useDashboardStore = create<DashboardState>((set, get) => {
  let isMounted = false;
  let config = watchSettings((newConfig) => {
    config = newConfig;
  });

  const tracker = createRequestTracker();
  async function updateStats() {
    const token = tracker.next();
    try {
      const resp = (await getMediaStatistics()) as unknown as MediaStatsResponse;
      if (!token.isLatest()) return;
      set({ stats: resp });
    } catch (err) {
      toastErrorIfNeeded(err);
    } finally {
      token.loaded();
    }
  }

  async function getData() {
    await withLoadingProgress(async () => {
      try {
        const [stats, resp1, resp2] = (await Promise.all([
          getMediaStatistics(),
          getRandomImages({ limit: Number(config.columns) * 2 }),
          getRandomVideos({ limit: Number(config.columns) * 2 }),
        ])) as unknown as [MediaStatsResponse, ListResponseImageMediaResponse, ListResponseVideoMediaResponse];
        set({ images: resp1.items, videos: resp2.items, stats });
      } catch (e) {
        toastErrorIfNeeded(e);
      }
    });
  }

  // 如果实现了导入的话，因为检测任务状态，更新数目？
  eventbus.on(EventNames.tagsUpdated, () => {
    if (!isMounted) return;
    updateStats();
  });
  eventbus.on(EventNames.groupsUpdated, () => {
    if (!isMounted) return;
    updateStats();
  });
  eventbus.on(EventNames.favoriteChanged, () => {
    if (!isMounted) return;
    updateStats();
  });
  eventbus.on(EventNames.trashUpdated, () => {
    if (!isMounted) return;
    updateStats();
  });

  return {
    stats: {
      tagCount: 0,
      groupCount: 0,
      trashCount: 0,
      totalImageSize: 0,
      totalVideoSize: 0,
      imageFeatureSize: 0,
      videoFeatureSize: 0,
      totalImageCount: 0,
      totalVideoCount: 0,
      favoriteImageCount: 0,
      favoriteVideoCount: 0,
      ungroupedMediaCount: 0,
      untaggedMediaCount: 0,
      ungroupedAndUntaggedCount: 0,
      newImagesLast7Days: 0,
      newVideosLast7Days: 0,
      avgImageSize: 0,
      avgVideoSize: 0,
      avgVideoDuration: 0,
      tagUsageDistribution: [],
      imageFormatDistribution: [],
      videoCodecDistribution: [],
      videoFormatDistribution: [],
      videoFpsDistribution: [],
      imageResolutionDistribution: [],
      videoResolutionDistribution: [],
      videoSizeDistribution: [],
      videoDurationDistribution: [],
    } as unknown as MediaStatsResponse,

    images: [] as ImageMediaResponse[],
    videos: [] as VideoMediaResponse[],

    async refreshRandomMedia(mediaType: MediaType) {
      await withLoadingProgress(async () => {
        try {
          const limit = Number(config.columns) * 2;
          if (mediaType === MediaType.image) {
            const resp = (await getRandomImages({ limit })) as unknown as ListResponseImageMediaResponse;
            set({ images: resp.items });
          } else if (mediaType === MediaType.video) {
            const resp = (await getRandomVideos({ limit })) as unknown as ListResponseVideoMediaResponse;
            set({ videos: resp.items });
          }
        } catch (e) {
          toastErrorIfNeeded(e);
        }
      });
    },

    useBootstrap() {
      useEffect(() => {
        isMounted = true;
        // 因为数据时随机的所有，需要保证页面后退时不要更新
        if (get().images.length === 0 && get().videos.length === 0) {
          getData();
        } else {
          updateStats();
        }
        return () => {
          isMounted = false;
        };
      }, []);
    },
  };
});
