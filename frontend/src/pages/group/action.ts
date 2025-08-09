import { useShallow } from "zustand/shallow";
import { toastErrorIfNeeded } from "@/api/fetcher.ts";
import { mediaAction } from "@/api/media-action.ts";
import { type MediaUpdateChanges, useMediaListStore } from "@/features/list/store.ts";
import { useConfirmModalControls } from "@/features/modals/confirm-modal.tsx";
import { useMoveMediaBetweenGroupsModalControls } from "@/features/modals/move-media-between-groups-modal.tsx";
import { useSelectionStore } from "@/features/selection/selection.ts";
import type { EntityRef } from "@/global";
import { useStableObject } from "@/hooks/use-stable-object.ts";
import { withLoadingProgress } from "@/lib/version-tracker.ts";

export function useGroupAction() {
  const { openConfirmModal } = useConfirmModalControls();
  const { openMoveMediaBetweenGroupsModal } = useMoveMediaBetweenGroupsModalControls();

  const applyUpdate = useMediaListStore((state) => state.applyUpdate);

  // 因为都是些 action 所以支持使用类似 context 的方法覆盖
  const refresh = (changes: MediaUpdateChanges) => applyUpdate("refresh", changes.deletedItems);

  // 这个isSelectedAll 需要根据页面模式来啊，或者只在特定页面开启
  const { selected, clearSelection } = useSelectionStore(
    useShallow((state) => {
      return {
        selected: state.selected,
        clearSelection: state.clearSelection,
      };
    }),
  );

  const bulkMoveMediaBetweenGroups = async (group: EntityRef) => {
    await openMoveMediaBetweenGroupsModal(group, selected, async () => {
      await withLoadingProgress(() => refresh({ deletedItems: selected }));
      requestAnimationFrame(clearSelection);
    });
  };

  const bulkRemoveMediaFromGroup = async (group: EntityRef) => {
    await openConfirmModal(
      selected.length === 1
        ? `确定将该媒体文件从“${group.name}”中移除吗？`
        : `确定将这 ${selected.length} 个媒体文件从“${group.name}”中移除吗？`,
      {
        okText: "移除",
        danger: true,
        title: "确认从分组移除",
      },
      async () => {
        await withLoadingProgress(async () => {
          await mediaAction.removeMediaFromGroup(group.id, selected).catch(toastErrorIfNeeded);
          await refresh({ deletedItems: selected });
          requestAnimationFrame(clearSelection);
        });
      },
    );
  };

  return useStableObject({
    bulkMoveMediaBetweenGroups,
    bulkRemoveMediaFromGroup,
  });
}
