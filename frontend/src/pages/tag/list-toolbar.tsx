import { memo } from "react";
import { useParams } from "react-router-dom";
import type { TagStatsResponse } from "@/api/petstore.ts";
import { MediaListSummary } from "@/features/list/media-list-summary.tsx";
import { SelectionToolbar } from "@/features/list/selection-toolbar.tsx";
import { AddTagActionButton } from "@/features/list/toolbar-actions/add-tag-action.tsx";
import { AddToFavoriteActionButton } from "@/features/list/toolbar-actions/add-to-favorite-action.tsx";
import { AddToGroupActionButton } from "@/features/list/toolbar-actions/add-to-group-action.tsx";
import { DisplayModeControl } from "@/features/list/toolbar-actions/display-mode-control.tsx";
import { MoveToTrashActionButton } from "@/features/list/toolbar-actions/move-to-trash-action.tsx";
import type { EntityRef } from "@/global";
import { MoveMediaBetweenTagsActionButton } from "@/pages/tag/move-media-between-tags-action.tsx";
import { RemoveTagAssociationActionButton } from "@/pages/tag/remove-tag-association-action.tsx";
import { useAllTags } from "@/stores/use-all-tags.ts";

export const TagMediaListToolbar = memo(() => {
  const { tagId } = useParams() as { tagId: string };
  const tag = useAllTags().find((val) => val.id === tagId) as TagStatsResponse | undefined;

  return (
    <div className="flex flex-col mt-4 mb-4">
      <div className="flex items-center justify-between">
        <MediaListSummary />
        <div className="flex items-center gap-8 max-md:hidden">
          <SelectionToolbar>
            <AddToFavoriteActionButton />
            <AddTagActionButton />
            <AddToGroupActionButton />
            <MoveMediaBetweenTagsActionButton tag={tag ?? ({} as EntityRef)} />
            <RemoveTagAssociationActionButton tag={tag ?? ({} as EntityRef)} />
            <MoveToTrashActionButton />
          </SelectionToolbar>
          <DisplayModeControl />
        </div>
      </div>
    </div>
  );
});
