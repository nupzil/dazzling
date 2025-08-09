import { useShallow } from "zustand/shallow";
import { toastErrorIfNeeded } from "@/api/fetcher.ts";
import { mediaAction } from "@/api/media-action.ts";
import { type MediaUpdateChanges, useMediaListStore } from "@/features/list/store.ts";
import { useConfirmModalControls } from "@/features/modals/confirm-modal.tsx";
import { useSelectionStore } from "@/features/selection/selection.ts";
import type { MediaResponse } from "@/global";
import { useStableObject } from "@/hooks/use-stable-object.ts";
import { withLoadingProgress } from "@/lib/version-tracker.ts";

export function useFavoriteAction() {
  const { openConfirmModal } = useConfirmModalControls();

  const applyUpdate = useMediaListStore((state) => state.applyUpdate);

  // 因为都是些 action 所以支持使用类似 context 的方法覆盖
  const refresh = (changes: MediaUpdateChanges) => applyUpdate("refresh", changes.deletedItems);

  // 这个isSelectedAll 需要根据页面模式来啊，或者只在特定页面开启
  const { selected, removeSelection, clearSelection } = useSelectionStore(
    useShallow((state) => {
      return {
        selected: state.selected,
        clearSelection: state.clearSelection,
        removeSelection: state.removeSelection,
      };
    }),
  );
  // 这个其实是用于收藏列表页面的，是删除
  const unmarkFavorite = async (data: MediaResponse) => {
    try {
      data.isFavorite = false;
      await withLoadingProgress(async () => {
        await mediaAction.unmarkAsFavorite([data.id]);
        await refresh({ deletedItems: [data.id] });
        removeSelection(data.id);
      });
      return true;
    } catch (err) {
      toastErrorIfNeeded(err);
      data.isFavorite = !data.isFavorite;
    }
    return false;
  };

  const bulkUnmarkFavorite = async () => {
    await openConfirmModal(
      selected.length === 1
        ? `你确定要取消收藏这个媒体文件吗？`
        : `你确定要取消收藏这 ${selected.length} 个媒体文件吗？`,
      {
        okText: "是的",
        title: "确认取消收藏",
      },
      async () => {
        await withLoadingProgress(async () => {
          await mediaAction.unmarkAsFavorite(selected).catch(toastErrorIfNeeded);
          await refresh({ deletedItems: selected });
          requestAnimationFrame(clearSelection);
        });
      },
    );
  };

  return useStableObject({
    unmarkFavorite,
    bulkUnmarkFavorite,
  });
}
