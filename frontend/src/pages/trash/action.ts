import { useShallow } from "zustand/shallow";
import { toastErrorIfNeeded } from "@/api/fetcher.ts";
import { mediaAction } from "@/api/media-action.ts";
import { type MediaUpdateChanges, useMediaListStore } from "@/features/list/store.ts";
import type { ModalStatus } from "@/features/modals/base/typed.ts";
import { useConfirmModalControls } from "@/features/modals/confirm-modal.tsx";
import { useSelectionStore } from "@/features/selection/selection.ts";
import { useStableObject } from "@/hooks/use-stable-object.ts";
import { withLoadingProgress } from "@/lib/version-tracker.ts";

export function useTrashAction() {
  const { openConfirmModal } = useConfirmModalControls();
  const { applyUpdate, total } = useMediaListStore(
    useShallow((state) => ({
      total: state.total,
      applyUpdate: state.applyUpdate,
    })),
  );

  // 因为都是些 action 所以支持使用类似 context 的方法覆盖
  const refresh = (changes: MediaUpdateChanges) => applyUpdate("refresh", changes.deletedItems);

  // 目前 reload 只在回收站页面使用
  const reload = () => applyUpdate("reload");

  // 这个isSelectedAll 需要根据页面模式来啊，或者只在特定页面开启
  const { selected, clearSelection, isSelectedAll } = useSelectionStore(
    useShallow((state) => {
      return {
        selected: state.selected,
        isSelectedAll: state.isSelectedAll,
        clearSelection: state.clearSelection,
      };
    }),
  );

  const restoreFromTrash = async () => {
    if (selected.length === 0 && !isSelectedAll) return;
    await openConfirmModal(
      !isSelectedAll && selected.length === 1
        ? `即将还原该媒体文件，它将恢复到原来的位置，并重新出现在相关列表中。`
        : `即将还原所选的 ${isSelectedAll ? total : selected.length} 个媒体文件，它们将恢复到原来的位置，并重新出现在相关列表中。`,
      {
        okText: "还原",
        title: "还原媒体文件",
      },
      async () => {
        await withLoadingProgress(async () => {
          if (isSelectedAll && selected.length === total) {
            await mediaAction.restoreAllTrashedMedia().catch(toastErrorIfNeeded);
            await reload();
          } else {
            await mediaAction.restoreTrashedMedia(selected).catch(toastErrorIfNeeded);
            await refresh({ deletedItems: selected });
          }
          requestAnimationFrame(clearSelection);
        });
      },
    );
  };

  const cleanTrash = async () => {
    if (selected.length === 0 && !isSelectedAll) return;
    const status: ModalStatus = await openConfirmModal(
      !isSelectedAll && selected.length === 1
        ? `该媒体文件将被永久删除，无法恢复。此操作不可撤销。`
        : `所选的 ${isSelectedAll ? total : selected.length} 个媒体文件将被永久删除，无法恢复。此操作不可撤销。`,
      {
        danger: true,
        okText: "删除",
        title: "永久删除",
      },
      async () => {
        await withLoadingProgress(async () => {
          // 不需要双重检查把
          if (isSelectedAll && selected.length === total) {
            await mediaAction.removeAllTrashedMedia().catch(toastErrorIfNeeded);
            await reload();
          } else {
            await mediaAction.removeTrashedMedia(selected).catch(toastErrorIfNeeded);
            await applyUpdate("refresh", selected);
          }
          requestAnimationFrame(clearSelection);
        });
      },
    );
    return status === "success";
  };

  return useStableObject({
    cleanTrash,
    restoreFromTrash,
  });
}
