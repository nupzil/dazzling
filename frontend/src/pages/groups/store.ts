import { useEffect } from "react";
import { create } from "zustand/react";
import { toastErrorIfNeeded } from "@/api/fetcher.ts";
import { mediaAction } from "@/api/media-action.ts";
import { type GroupListResponse, type GroupStatsResponse, getAllMediaGroups } from "@/api/petstore.ts";
import { createRequestTracker } from "@/lib/version-tracker";

interface GroupListState {
  items: GroupStatsResponse[];
}

interface GroupListAction {
  useBootstrap(): void;

  reload(): Promise<void>;

  onDelete(item: GroupStatsResponse): Promise<void>;

  onOrderChange(items: GroupStatsResponse[]): Promise<void>;
}

export const useGroupListStore = create<GroupListState & GroupListAction>((set) => {
  const tracker = createRequestTracker();

  async function fetchData() {
    try {
      const token = tracker.next(true);
      const resp = (await getAllMediaGroups().finally(token.loaded)) as unknown as GroupListResponse;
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
    async onDelete(item: GroupStatsResponse) {
      try {
        await mediaAction.removeGroup(item);
        await fetchData();
      } catch (e) {
        toastErrorIfNeeded(e);
      }
    },
    async onOrderChange(items: GroupStatsResponse[]) {
      try {
        set({ items });
        await mediaAction.reorderGroup(items.map((val) => val.id));
        await fetchData();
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
