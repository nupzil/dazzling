import { memo } from "react";
import { MediaListSummary } from "@/features/list/media-list-summary.tsx";
import { SelectionToolbar } from "@/features/list/selection-toolbar.tsx";
import { DisplayModeControl } from "@/features/list/toolbar-actions/display-mode-control.tsx";
import { CleanTrashedMediaActionButton } from "@/pages/trash/clean-trashed-media-action.tsx";
import { RestoreTrashedMediaActionButton } from "@/pages/trash/restore-trashed-media-action.tsx";

export const TrashedMediaListToolbar = memo(() => {
  return (
    <div className="flex flex-col mt-4 mb-4">
      <div className="flex items-center justify-between">
        <MediaListSummary />
        <div className="flex items-center gap-8 max-md:hidden">
          <SelectionToolbar>
            <RestoreTrashedMediaActionButton />
            <CleanTrashedMediaActionButton />
          </SelectionToolbar>
          <DisplayModeControl />
        </div>
      </div>
    </div>
  );
});
