import { create } from "zustand/react";
import { toastErrorIfNeeded } from "@/api/fetcher.ts";
import {
  type GroupListResponse,
  type GroupStatsResponse,
  getAllMediaGroups,
  getAllMediaTags,
  type TagListResponse,
  type TagStatsResponse,
} from "@/api/petstore.ts";
import { EventNames, eventbus } from "@/config/events.ts";
import { createRequestTracker } from "@/lib/version-tracker";

interface State {
  allTags: TagStatsResponse[];
  allGroups: GroupStatsResponse[];
  ensureAllTagsFetched: () => Promise<void>;
  ensureAllGroupsFetched: () => Promise<void>;
}
// 这里的数据主要是供应各个筛选项的，而不是标签列表页与分组列表页，不需要 progress
// 这里的机制是保证进入下个页面时如果需要这里的数据，那么它就是最新的（触发请求），它不会在当前页一直触发更新
// 可以将一些可变的配置放在这里
export const useAppStore = create<State>((set, get) => {
  // 浪费一些请求算了，事件太麻烦了
  let needReloadTags = true;
  let needReloadGroups = true;
  const tagsTracker = createRequestTracker();
  const groupsTracker = createRequestTracker();

  // 只是标记需要更新，下次调用 ensureAllTagsFetched 才会触发加载
  // 可能浪费一些请求，但是状态管理比较方便，因为不少地方，可能是同一个页面，没法再次调用 ensureAllFetched 方法的，这样只在 media-action 拦截
  // 虽然浪费请求，但是简单了很多
  eventbus.on(EventNames.tagsUpdated, () => {
    needReloadTags = true;
    get().ensureAllTagsFetched();
  });
  eventbus.on(EventNames.groupsUpdated, () => {
    needReloadGroups = true;
    get().ensureAllGroupsFetched();
  });

  return {
    allTags: [] as TagStatsResponse[],
    allGroups: [] as GroupStatsResponse[],
    async ensureAllTagsFetched() {
      try {
        if (!needReloadTags) return;
        needReloadTags = false;
        const token = tagsTracker.next();
        const resp = (await getAllMediaTags().finally(token.loaded)) as unknown as TagListResponse;
        if (!token.isLatest()) return;
        set({ allTags: resp.items });
      } catch (e) {
        toastErrorIfNeeded(e);
      }
    },
    async ensureAllGroupsFetched() {
      try {
        if (!needReloadGroups) return;
        needReloadGroups = false;
        const token = groupsTracker.next();
        const resp = (await getAllMediaGroups().finally(token.loaded)) as unknown as GroupListResponse;
        if (!token.isLatest()) return;
        set({ allGroups: resp.items });
      } catch (e) {
        toastErrorIfNeeded(e);
      }
    },
  };
});
