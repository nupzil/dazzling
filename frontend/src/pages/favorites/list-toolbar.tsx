import { memo } from "react";
import { MediaListSummary } from "@/features/list/media-list-summary.tsx";
import { SelectionToolbar } from "@/features/list/selection-toolbar.tsx";
import { AddTagActionButton } from "@/features/list/toolbar-actions/add-tag-action.tsx";
import { AddToGroupActionButton } from "@/features/list/toolbar-actions/add-to-group-action.tsx";
import { DisplayModeControl } from "@/features/list/toolbar-actions/display-mode-control.tsx";
import { MoveToTrashActionButton } from "@/features/list/toolbar-actions/move-to-trash-action.tsx";
import { RemoveFromFavoriteActionButton } from "@/pages/favorites/remove-from-favorite-action.tsx";

export const FavoriteMediaListToolbar = memo(() => {
  return (
    <div className="flex flex-col mt-4 mb-4">
      <div className="flex items-center justify-between">
        <MediaListSummary />
        <div className="flex items-center gap-8 max-md:hidden">
          <SelectionToolbar>
            <AddTagActionButton />
            <AddToGroupActionButton />
            <RemoveFromFavoriteActionButton />
            <MoveToTrashActionButton />
          </SelectionToolbar>
          <DisplayModeControl />
        </div>
      </div>
    </div>
  );
});
