import { useEffect } from "react";
import { useShallow } from "zustand/shallow";
import { toastErrorIfNeeded } from "@/api/fetcher.ts";
import { mediaAction } from "@/api/media-action.ts";
import type { SimilarMethod } from "@/api/petstore.ts";
import { useRouterNavigate } from "@/app/navigate.ts";
import { GridPagingMode } from "@/config/enums.ts";
import { type MediaUpdateChanges, useMediaListStore } from "@/features/list/store.ts";
import type { ModalStatus } from "@/features/modals/base/typed.ts";
import { useBulkAddMediaToGroupsModalControls } from "@/features/modals/bulk-add-media-to-groups-modal.tsx";
import { useBulkAddTagToMediaModalControls } from "@/features/modals/bulk-add-tag-to-media-modal.tsx";
import { useConfirmModalControls } from "@/features/modals/confirm-modal.tsx";
import { useEditMediaDescriptionModalControls } from "@/features/modals/edit-media-description-modal.tsx";
import { useEditMediaGroupsModalControls } from "@/features/modals/edit-media-group-modal.tsx";
import { useEditMediaTagsModalControls } from "@/features/modals/edit-media-tag-modal.tsx";
import { useSelectionStore } from "@/features/selection/selection.ts";
import type { EntityRef, MediaResponse } from "@/global";
import { useStableCallback } from "@/hooks/use-stable-callback.ts";
import { useStableObject } from "@/hooks/use-stable-object.ts";
import { withLoadingProgress } from "@/lib/version-tracker.ts";

// 覆盖内置的刷新方法，因为内置的刷新是依赖于 useMediaListStore 的状态的，如果不使用 useMediaListStore 的话，就不能使用这个刷新方法了。
const context = {
  refresh: undefined as ((changes: MediaUpdateChanges) => Promise<void>) | undefined,
};

export function useMediaActionsContext(callback: (ctx: typeof context) => () => void) {
  const callbackRef = useStableCallback(callback);
  useEffect(() => callbackRef(context), []);
}
// 内部没有取消事件默认行为的操作，需要外部主动控制
// 一些通用的操作
export function useMediaActions() {
  const jump = useRouterNavigate();
  const { openConfirmModal } = useConfirmModalControls();
  const { openEditMediaTagsModal } = useEditMediaTagsModalControls();
  const { openEditMediaGroupModal } = useEditMediaGroupsModalControls();
  const { openEditMediaDescriptionModal } = useEditMediaDescriptionModalControls();
  const { openBulkAddTagToMediaModal } = useBulkAddTagToMediaModalControls();
  const { openBulkAddMediaToGroupsModal } = useBulkAddMediaToGroupsModalControls();

  // 某种意义上 mode 是全局的
  const { applyUpdate, mode, onDisplayModeChange } = useMediaListStore(
    useShallow((state) => ({
      mode: state.mode,
      applyUpdate: state.applyUpdate,
      onDisplayModeChange: state.onDisplayModeChange,
    })),
  );

  // 因为都是些 action 所以支持使用类似 context 的方法覆盖
  const refresh = context.refresh || ((changes) => applyUpdate("refresh", changes.deletedItems));

  const { selected, clearSelection, removeSelection } = useSelectionStore(
    useShallow((state) => {
      return {
        selected: state.selected,
        clearSelection: state.clearSelection,
        removeSelection: state.removeSelection,
      };
    }),
  );

  const editMediaDescription = async (data: MediaResponse) => {
    await openEditMediaDescriptionModal(data, async () => {
      await refresh({ updatedItems: [data.id] });
    });
  };

  const editMediaGroups = async (data: MediaResponse) => {
    await openEditMediaGroupModal(data.id, data.groups as unknown as EntityRef[], async () => {
      await refresh({ updatedItems: [data.id] });
    });
  };

  const editMediaTags = async (data: MediaResponse) => {
    await openEditMediaTagsModal(data.id, data.tags as unknown as EntityRef[], async () => {
      await refresh({ updatedItems: [data.id] });
    });
  };

  const togglePaginationMode = () => {
    onDisplayModeChange(mode === GridPagingMode.Paginated ? GridPagingMode.Virtual : GridPagingMode.Paginated);
  };

  const goToMediaDetail = (data: MediaResponse) => {
    jump.gotoMediaDetail(data);
  };

  const goToSimilarMediaView = (data: MediaResponse) => {
    const searchParams = new URLSearchParams(window.location.search);
    if (searchParams.get("method")) {
      jump.gotoSimilarMedia(data, searchParams.get("method") as SimilarMethod);
    } else {
      jump.gotoSimilarMedia(data);
    }
  };

  const bulkAddTagsToMedia = async () => {
    await openBulkAddTagToMediaModal(selected, async () => {
      await refresh({ updatedItems: selected });
      requestAnimationFrame(clearSelection);
    });
  };

  const bulkAddGroupsToMedia = async () => {
    await openBulkAddMediaToGroupsModal(selected, async () => {
      await refresh({ updatedItems: selected });
      requestAnimationFrame(clearSelection);
    });
  };

  const bulkMarkFavorite = async () => {
    await mediaAction.markAsFavorite(selected).catch(toastErrorIfNeeded);
    await refresh({ updatedItems: selected });
    requestAnimationFrame(clearSelection);
  };

  const toggleFavorite = async (data: MediaResponse) => {
    try {
      if (data.isFavorite) {
        data.isFavorite = false;
        await mediaAction.unmarkAsFavorite([data.id]);
      } else {
        data.isFavorite = true;
        await mediaAction.markAsFavorite([data.id]);
      }
      await refresh({ updatedItems: [data.id] });
    } catch (err) {
      toastErrorIfNeeded(err);
      data.isFavorite = !data.isFavorite;
    }
  };

  const moveToTrash = async (data: MediaResponse) => {
    const status: ModalStatus = await openConfirmModal(
      `确定将该媒体文件移入回收站吗？可在回收站恢复。`,
      {
        danger: true,
        okText: "删除",
        title: "确认删除",
      },
      async () => {
        await withLoadingProgress(async () => {
          await mediaAction.moveToTrash([data.id]).catch(toastErrorIfNeeded);
          await refresh({ deletedItems: [data.id] });
          // 此时可能有其他的选中，也可能没有，需要这个特殊的方法处理
          requestAnimationFrame(() => removeSelection(data.id));
        });
      },
    );
    return status === "success";
  };

  const moveToTrashSelected = async () => {
    const status: ModalStatus = await openConfirmModal(
      selected.length === 1
        ? `确定将该媒体文件移入回收站吗？可在回收站恢复。`
        : `确定将所选的 ${selected.length} 个媒体文件移入回收站吗？可在回收站恢复。`,
      {
        danger: true,
        okText: "删除",
        title: "确认删除",
      },
      async () => {
        // 由这个小工具管理进度条了，不手动引入 nProgress 了
        // 因为删除动画的数据更新会在 refresh 加载到新数据时才执行删除与更新动画，也可能是同步的执行动画的。
        // 网速快都无所谓，网速慢，进度条 + 加载完数据再执行动画可能比较好，
        // 目前的方案是：同时执行动画与 refresh 并且 删除操作带请求进度
        // 可以修改为，删除与refresh为一组操作，带请求进度，数据加载完成再执行动画
        // 但是这个项目的环境网络环境应该挺好的。
        await withLoadingProgress(async () => {
          await mediaAction.moveToTrash(selected).catch(toastErrorIfNeeded);
          // 不要着急清除选择，延时再动画完成后更好？
          await refresh({ deletedItems: selected });
          requestAnimationFrame(clearSelection);
        });
      },
    );
    return status === "success";
  };

  return useStableObject({
    editMediaTags,
    editMediaGroups,
    editMediaDescription,
    goToMediaDetail,
    goToSimilarMediaView,
    bulkMarkFavorite,
    bulkAddTagsToMedia,
    bulkAddGroupsToMedia,
    moveToTrash,
    moveToTrashSelected,
    toggleFavorite,
    togglePaginationMode,
  });
}
