import { isEqual } from "radash";
import { useCallback, useMemo, useRef } from "react";
import { useSearchParams } from "react-router-dom";
import type { Pagination } from "@/api/petstore.ts";
import { DefaultMediaListToolbar } from "@/features/list/default-media-list-toolbar.tsx";
import { MediaLayoutSwitcher } from "@/features/list/media-layout-switcher.tsx";
import { useMediaListStore } from "@/features/list/store.ts";
import { useUpdateEffect } from "@/hooks/use-update-effect.ts";
import { VideoFilter } from "@/pages/videos/filter";
import {
  fetchVideoList,
  formatQueryAsUrlSearchParams,
  parseQueryFromUrlSearchParams,
  type VideoListQuery,
} from "@/pages/videos/store";

export default function VideoListPage() {
  // 使用 setSearchParams 不触发渲染，反而导致状态处理更加麻烦
  const [searchParams, setSearchParams] = useSearchParams();
  const isFirstCall = useRef(true);
  const resetWith = useMediaListStore((state) => state.resetWith);
  const useBootstrap = useMediaListStore((state) => state.useBootstrap);

  const [initQuery, initPager] = useMemo(() => parseQueryFromUrlSearchParams(searchParams), [searchParams]);

  const fetcher = useCallback(
    (pager: Required<Pagination>, query: VideoListQuery) => {
      if (!isFirstCall.current) {
        const params = formatQueryAsUrlSearchParams(pager, query);
        if (!isEqual(query, initQuery) || pager.page !== initPager.page) {
          setSearchParams(params, { replace: false });
        }
      }
      isFirstCall.current = false;
      return fetchVideoList(pager, query);
    },
    [setSearchParams],
  );

  useBootstrap(fetcher, { ...initQuery, page: initPager.page });

  useUpdateEffect(() => {
    // 内部会与上一次请求的参数做比较的
    resetWith({ ...initQuery, page: initPager.page });
  }, [initQuery, initPager.page]);

  return (
    <div className="py-2 md:py-6">
      <VideoFilter defaultQuery={initQuery} />
      <DefaultMediaListToolbar />
      <MediaLayoutSwitcher />
    </div>
  );
}
