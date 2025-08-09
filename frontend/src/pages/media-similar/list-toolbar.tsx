import { memo } from "react";
import { useSetting } from "@/config/store.ts";
import { SelectionToolbar } from "@/features/list/selection-toolbar.tsx";
import { AddTagActionButton } from "@/features/list/toolbar-actions/add-tag-action.tsx";
import { AddToFavoriteActionButton } from "@/features/list/toolbar-actions/add-to-favorite-action.tsx";
import { AddToGroupActionButton } from "@/features/list/toolbar-actions/add-to-group-action.tsx";
import { MoveToTrashActionButton } from "@/features/list/toolbar-actions/move-to-trash-action.tsx";
import { useSelectionStore } from "@/features/selection/selection.ts";
import { useMediaSimilarListStore } from "@/pages/media-similar/store.ts";

export const SimilarMediaListToolbar = memo(() => {
  const similarityTopKCount = useSetting((state) => state.similarityTopK);
  const count = useMediaSimilarListStore((state) => state.items.length);
  const selectedCount = useSelectionStore((state) => state.selected.length);
  return (
    <div className="flex flex-col mt-4 mb-4">
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-2 py-1">
          <p className="flex gap-1 text-base text-gray-700 dark:text-gray-300">
            Top
            <strong className="text-lg font-bold text-gray-900 dark:text-gray-100">{count}</strong>
            most similar media items
            <span className="flex items-center text-sm text-gray-500 dark:text-gray-400">
              (showing up to {similarityTopKCount})
            </span>
          </p>
          {selectedCount > 0 && (
            <p className="text-base font-semibold text-blue-600 dark:text-blue-400">
              (<strong className="font-bold">{selectedCount}</strong> selected)
            </p>
          )}
        </div>
        <div className="flex items-center gap-8 max-md:hidden">
          <SelectionToolbar>
            <AddToFavoriteActionButton />
            <AddTagActionButton />
            <AddToGroupActionButton />
            <MoveToTrashActionButton />
          </SelectionToolbar>
        </div>
      </div>
    </div>
  );
});
