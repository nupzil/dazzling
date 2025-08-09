import { isEqual, omit } from "radash";
import { useEffect } from "react";
import { create } from "zustand/react";
import { toastErrorIfNeeded } from "@/api/fetcher.ts";
import type {
  ImageMediaSortField,
  MediaListResponse,
  MediaSortField,
  Pagination,
  SortOrder,
  VideoMediaSortField,
} from "@/api/petstore.ts";
import { GridPagingMode } from "@/config/enums.ts";
import { getDefaultPageMode } from "@/config/hooks.ts";
import { watchSettings } from "@/config/store.ts";
import { useSelectionStore } from "@/features/selection/selection.ts";
import type { MediaResponse } from "@/global.d.ts";
import { createRequestTracker } from "@/lib/version-tracker";

// 支持不同的媒体列表，他们的接口参数等都不同，这里只是提供一种复用的能力，所以对具体类型不在意
export interface ListQuery {
  // 这里标记可选，主要是因为不想在这里提供默认值，并且对于这里它确实不关心，但是 card 却依赖它
  orderBy?: {
    direction: SortOrder;
    field: MediaSortField | ImageMediaSortField | VideoMediaSortField;
  };
}

interface ListState {
  page: number;
  total: number;
  pageSize: number;
  query: ListQuery;
  mode: GridPagingMode;
  items: MediaResponse[];
  // 因为卡片需要一个跨组件状态, 表示卡片的 ContextMenu 是否打开
  // FIXME 换个写法？
  contextId: string;
  // 第一次渲染需要骨架屏
  isFirstLoading: boolean;
  // 等待动画完成后更新的新数据，目前都是完全替换
  nextItems: MediaResponse[];
  // 实现列表下次更新可能会删除的数据，为了支持删除动画
  // 两种动画策略：
  // 1. 触发删除操作后，先执行删除操作与 applyUpdate 方法，注意需要包装请求进度条，然后在 拉到新数据后，不做校验（是不是可以校验一下那些成功删除了？）
  // 设置 pendingDeletionIds 与 nextItems 的值，此时卡片订阅到自己再 pendingDeletionIds 中，则触发自己的删除动画，动画完成后执行 markAnimationComplete
  // markAnimationComplete 方法中如果是最后一个动画，则执行数据的更新
  // 2. 触发删除操作后，执行删除操作成功后（需要包装进度），调用 applyUpdate 方法，此方法内设置 pendingDeletionIds 此时也就开始了动画，也就是动画与数据更新是并行的
  // 数据响应后，检查是否仍然有进行中的动画，没有就更新，否则等待动画完成后更新。
  pendingDeletionIds: string[];
}

// 用于 refresh 操作，表示此次 refresh 的原因是可能是这些 items 收到影响了
export type MediaUpdateChanges = {
  addedItems?: string[];
  updatedItems?: string[];
  deletedItems?: string[];
};

export type Fetcher<T extends ListQuery = ListQuery> = (
  pager: Required<Pagination>,
  query: T,
) => Promise<MediaListResponse>;

interface ListAction<T extends ListQuery> {
  reload(): Promise<void>;

  refresh(): Promise<void>;

  resetWith(params: ListQuery & { page: number }): Promise<void>;

  // 后期可能是给跨组件使用的一些杂项的修改方法
  updateContextValue(key: string, value: any): void;

  markAnimationComplete(mediaId: string): void;

  // 支持删除动画的更新操作
  applyUpdate(type: "reload" | "refresh", deletedIds?: string[]): Promise<void>;

  // 使用方需要注入它的数据加载器
  useBootstrap(fetcher: Fetcher<T>, defaultQuery: T & { page?: number }): void;

  loadNext(page: number | null): Promise<void>;

  onFilterValueChange(query: T): Promise<void>;

  onDisplayModeChange(mode: GridPagingMode): Promise<void>;
}

type State = ListState & ListAction<any>;

// 这里其实限定的接口类型，只能在接口返回 MediaListResponse 类型数据的场景中使用
// FIXME 目前URL参数同步搞得太复杂了
// 1. 使用方在 fetcher 中做同步，需要判断 url 解析到的参数，是否与传递进来的参数相同，如果不同才进行同步
// 2. 使用方需要监听 searchParams 的变化，如果其发生改变需要调用 resetWidth 方法触发一次重置，
// 3. 因为是 resetWidth 触发的请求，所以内部状态已经重置，传递给 fetcher 也会是相同的，就会跳过
// 4. 其他操作触发请求，触发状态同步的话，同步后的参数变化会触发 resetWith，此时其内部会判断参数是否相同，如果相同会忽略。

// 1. 状态同步，表单、store，另外表单的重置不能触发请求
//
export const useMediaListStore = create<State>()((set, get) => {
  // @ts-ignore
  let fetcher: Fetcher = null;
  let doApplyUpdateCount = 0;
  const tracker = createRequestTracker();
  let prevQuery: (ListQuery & { page: number }) | null = null;
  let config = watchSettings((newConfig) => {
    config = newConfig;
    set({ pageSize: config.pageSize });
  });

  async function fetchData(
    page: number,
    useProgress: boolean,
    needLoading = false,
    isRefresh = false,
    doDeletedIds: string[] = [],
  ) {
    try {
      const { mode, query, items, pageSize } = get();
      const pager = { page: page, pageSize };
      prevQuery = { ...query, page };
      if (needLoading) {
        set({ isFirstLoading: true });
      }
      const token = tracker.next(useProgress);
      const data = await fetcher(pager, query).finally(token.loaded);
      if (!token.isLatest()) return;
      // 如果需要支持删除动画
      if (doDeletedIds.length > 0) {
        doApplyUpdateCount = doDeletedIds.length;
        set({ nextItems: data.items, pendingDeletionIds: doDeletedIds, total: data.totalItems });
        return;
      }
      // 全量更新 or 分页追加
      // 无限加载模式的不存在 refresh 它的 refresh 相当于 reload
      // refresh 就是刷新当前页的数据，而 reload 是回到第一页
      if (mode === GridPagingMode.Paginated || page === 1 || isRefresh) {
        set({ total: data.totalItems, items: data.items });
      } else {
        set({ total: data.totalItems, items: [...items, ...data.items] });
      }
    } catch (e) {
      toastErrorIfNeeded(e);
    } finally {
      if (needLoading) set({ isFirstLoading: false });
    }
  }

  return {
    page: 1,
    total: 0,
    items: [],
    query: {},
    nextItems: [],
    contextId: "",
    isFirstLoading: true,
    pendingDeletionIds: [],
    pageSize: config.pageSize,
    mode: getDefaultPageMode(config),

    updateContextValue(key: string, value: any) {
      set({ [key]: value });
    },

    // 切换模式不需要重新加载数据，因为其数据必定存在内存中
    async onDisplayModeChange(mode: GridPagingMode) {
      const { page, items } = get();
      if (mode === GridPagingMode.Paginated) {
        // 切换至分页模式时复用第一页数据
        set({ mode, page: 1, items: items.length <= config.pageSize ? items : items.slice(0, config.pageSize) });
      } else {
        if (page === 1) {
          set({ mode, page: 1, items: items });
        } else {
          set({ mode, page: 1, items: [] });
          await fetchData(1, true);
        }
      }
    },
    async onFilterValueChange(query: ListQuery) {
      if (isEqual({ ...query, page: get().page }, prevQuery)) return;
      set({ query: query, page: 1 });
      await fetchData(1, true);
    },
    async reload() {
      await get().applyUpdate("reload");
    },
    async refresh() {
      await get().applyUpdate("refresh");
    },
    async loadNext(page: number | null) {
      if (page !== null) {
        set({ page: page });
        window.scrollTo({ top: 0, behavior: "smooth" });
        await fetchData(page, true);
      } else {
        const { page } = get();
        set({ page: page + 1 });
        await fetchData(page + 1, false);
      }
    },
    // 标记某个卡片的删除动画执行完毕了，但是内部并不需要知道是那个卡片完毕了，但是这里仍然传递这个参数
    markAnimationComplete(_mediaId: string) {
      doApplyUpdateCount--;
      const { nextItems } = get();
      if (doApplyUpdateCount === 0) {
        requestAnimationFrame(() => {
          set({ items: nextItems, nextItems: [], pendingDeletionIds: [] });
        });
      }
    },
    async applyUpdate(type: "reload" | "refresh", deletedIds?: string[]) {
      // 虚拟列表的刷新与表格的不同，表格只能操作当前页，虚拟列表能跨页，只能重新刷新，但是目前我操作栏目没有做吸顶设计，其实无感的？
      if (type === "refresh" && get().mode === GridPagingMode.Paginated) {
        await fetchData(get().page, true, false, true, deletedIds);
      } else {
        set({ page: 1 });
        await fetchData(1, true, false, false, deletedIds);
      }
    },
    async resetWith(params: ListQuery & { page: number }) {
      if (isEqual(params, prevQuery)) return;
      set({
        total: 0,
        items: [],
        nextItems: [],
        page: params.page,
        pendingDeletionIds: [],
        query: omit(params, ["page"]),
      });
      return fetchData(params.page, false, true);
    },
    useBootstrap(_fetcher: Fetcher, defaultQuery: ListQuery & { page?: number }) {
      fetcher = _fetcher;
      if (fetcher === null) throw new Error("useBootstrap must be called after useMediaListStore.useBootstrap");
      const clearSelection = useSelectionStore((state) => state.clearSelection);

      useEffect(() => {
        // 上下左右都被占用了
        const onKeydown = (ev: KeyboardEvent) => {
          const { page, mode, pageSize, total, loadNext } = get();
          if (mode === GridPagingMode.Virtual) return;
          // 点击切换时，会触发键盘的取消选中，而快捷键需要自己来了
          if (ev.key === "PageUp") {
            ev.preventDefault();
            if (page === 1) return;
            clearSelection();
            loadNext(page - 1);
          } else if (ev.key === "PageDown") {
            ev.preventDefault();
            if (page >= Math.ceil(total / pageSize)) return;
            clearSelection();
            loadNext(page + 1);
          }
        };
        window.addEventListener("keydown", onKeydown);
        return () => {
          window.removeEventListener("keydown", onKeydown);
        };
      }, []);

      useEffect(() => {
        prevQuery = null;
        const { resetWith } = get();
        resetWith({ ...defaultQuery, page: defaultQuery.page || 1 });
      }, []);
    },
  };
});
