import { useEffect } from "react";
import { create } from "zustand/react";
import { toastErrorIfNeeded } from "@/api/fetcher.ts";
import { getAllTaskProgress, type TaskListResponse, type TaskResponse, TaskStatus } from "@/api/petstore.ts";
import { createRequestTracker } from "@/lib/version-tracker.ts";

interface State {
  page: number;
  total: number;
  pageSize: number;
  isLoading: boolean;
  items: TaskResponse[];
  status: TaskStatus[];

  loadMore(page: number): Promise<void>;
  onStatusFilterChange(status: TaskStatus): Promise<void>;
  useBootstrap(): void;
}

export const useTaskStore = create<State>((set, get) => {
  let intervalId: number | null = null;
  const tracker = createRequestTracker();

  function startLoopFetch() {
    intervalId = setInterval(() => {
      const { page } = get();
      fetchData(page);
    }, 5000) as unknown as number;
  }

  function stopLoopFetch() {
    if (intervalId !== null) {
      clearInterval(intervalId);
    }
  }

  async function fetchData(page: number) {
    const token = tracker.next();
    try {
      const { status, pageSize } = get();
      set({ isLoading: true });
      const resp = (await getAllTaskProgress({
        page,
        pageSize,
        status: status.length === 0 ? undefined : status,
      })) as unknown as TaskListResponse;
      if (!token.isLatest()) return;
      stopLoopFetch();
      if (resp.items.some((val) => val.status === TaskStatus.processing || val.status === TaskStatus.pending)) {
        startLoopFetch();
      }
      set({ items: resp.items, total: resp.totalItems });
    } catch (e) {
      toastErrorIfNeeded(e);
    } finally {
      token.loaded();
      set({ isLoading: false });
    }
  }

  return {
    page: 1,
    total: 0,
    items: [],
    status: [],
    pageSize: 12,
    isLoading: false,

    async loadMore(page: number) {
      set({ page: page });
      await fetchData(page);
    },
    async onStatusFilterChange(status: TaskStatus) {
      if (get().status.includes(status)) {
        set({ status: [], page: 1 });
      } else {
        set({ status: [status], page: 1 });
      }
      await fetchData(1);
    },

    useBootstrap() {
      useEffect(() => {
        fetchData(1);
        return stopLoopFetch;
      }, []);
    },
  };
});
