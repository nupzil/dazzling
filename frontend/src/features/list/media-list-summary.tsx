import { memo } from "react";
import { useShallow } from "zustand/shallow";
import { useMediaListStore } from "@/features/list/store.ts";
import { useSelectionStore } from "@/features/selection/selection.ts";

export const MediaListSummary = memo(() => {
  const total = useMediaListStore((state) => state.total);

  const { selected, isSelectedAll } = useSelectionStore(
    useShallow((state) => {
      return {
        selected: state.selected,
        isSelectedAll: state.isSelectedAll,
      };
    }),
  );
  return (
    <div className="flex items-baseline space-x-2 py-1">
      <p className="text-base text-gray-700 dark:text-gray-300">
        Found <strong className="text-lg font-bold text-gray-900 dark:text-gray-100">{total}</strong> media items
      </p>
      {(selected.length > 0 || isSelectedAll) && (
        <p className="text-base font-semibold text-blue-600 dark:text-blue-400">
          (<strong className="font-bold">{isSelectedAll ? total : selected.length}</strong> selected)
        </p>
      )}
    </div>
  );
});
