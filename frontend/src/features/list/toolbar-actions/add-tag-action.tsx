import { TagsIcon } from "lucide-react";
import { memo } from "react";
import { AsyncButton } from "@/components/async-button.tsx";
import { SimpleTooltip } from "@/components/tooltip.tsx";
import { useMediaActions } from "@/features/actions.ts";

export const AddTagActionButton = memo(() => {
  const actionRef = useMediaActions();

  const editTags = async (ev: MouseEvent) => {
    ev.stopPropagation();
    await actionRef.bulkAddTagsToMedia();
  };
  return (
    <SimpleTooltip tip="添加标签">
      <AsyncButton onClick={editTags} variant="secondary" size="icon">
        <TagsIcon className="text-primary" />
      </AsyncButton>
    </SimpleTooltip>
  );
});
