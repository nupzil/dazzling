import { memo } from "react";
import { useParams } from "react-router-dom";
import type { GroupStatsResponse } from "@/api/petstore.ts";
import { MediaListSummary } from "@/features/list/media-list-summary.tsx";
import { SelectionToolbar } from "@/features/list/selection-toolbar.tsx";
import { AddTagActionButton } from "@/features/list/toolbar-actions/add-tag-action.tsx";
import { AddToFavoriteActionButton } from "@/features/list/toolbar-actions/add-to-favorite-action.tsx";
import { AddToGroupActionButton } from "@/features/list/toolbar-actions/add-to-group-action.tsx";
import { DisplayModeControl } from "@/features/list/toolbar-actions/display-mode-control.tsx";
import { MoveToTrashActionButton } from "@/features/list/toolbar-actions/move-to-trash-action.tsx";
import type { EntityRef } from "@/global";
import { MoveMediaBetweenGroupsActionButton } from "@/pages/group/move-media-between-groups-action.tsx";
import { RemoveFromGroupActionButton } from "@/pages/group/remove-from-group-action.tsx";
import { useAllGroups } from "@/stores/use-all-groups.ts";

export const GroupMediaListToolbar = memo(() => {
  const { groupId } = useParams() as { groupId: string };
  const album = useAllGroups().find((val) => val.id === groupId) as GroupStatsResponse | undefined;

  return (
    <div className="flex flex-col mt-4 mb-4">
      <div className="flex items-center justify-between">
        <MediaListSummary />
        <div className="flex items-center gap-8 max-md:hidden">
          <SelectionToolbar>
            <AddToFavoriteActionButton />
            <AddTagActionButton />
            <AddToGroupActionButton />
            <MoveMediaBetweenGroupsActionButton group={album ?? ({} as EntityRef)} />
            <RemoveFromGroupActionButton group={album ?? ({} as EntityRef)} />
            <MoveToTrashActionButton />
          </SelectionToolbar>
          <DisplayModeControl />
        </div>
      </div>
    </div>
  );
});
