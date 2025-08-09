import { useEffect } from "react";
import { create } from "zustand/react";
import { toastErrorIfNeeded } from "@/api/fetcher.ts";
import { mediaAction } from "@/api/media-action.ts";
import { getAllMediaTags, type TagListResponse, type TagStatsResponse } from "@/api/petstore.ts";
import { createRequestTracker } from "@/lib/version-tracker";

interface TagListState {
  items: TagStatsResponse[];
}

interface TagListAction {
  useBootstrap(): void;
  reload(): Promise<void>;
  onDelete(item: TagStatsResponse): Promise<void>;
}

export const useTagListStore = create<TagListState & TagListAction>((set) => {
  const tracker = createRequestTracker();

  async function fetchData() {
    try {
      const token = tracker.next(true);
      const resp = (await getAllMediaTags().finally(token.loaded)) as unknown as TagListResponse;
      if (!token.isLatest()) return;
      set({ items: resp.items });
    } catch (e) {
      toastErrorIfNeeded(e);
    }
  }

  return {
    items: [],
    async reload() {
      await fetchData();
    },
    async onDelete(item: TagStatsResponse) {
      try {
        await mediaAction.removeTag(item);
      } catch (e) {
        toastErrorIfNeeded(e);
      }
    },
    useBootstrap() {
      useEffect(() => {
        fetchData();
      }, []);
    },
  };
});
