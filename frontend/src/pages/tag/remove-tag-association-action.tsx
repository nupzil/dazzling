import { CircleMinusIcon } from "lucide-react";
import { memo } from "react";
import { AsyncButton } from "@/components/async-button.tsx";
import { SimpleTooltip } from "@/components/tooltip.tsx";
import type { EntityRef } from "@/global.d.ts";
import { useTagAction } from "@/pages/tag/action.ts";

export const RemoveTagAssociationActionButton = memo(({ tag }: { tag: EntityRef }) => {
  const actionRef = useTagAction();

  const removeMediaFromTag = async (ev: MouseEvent) => {
    ev.stopPropagation();
    await actionRef.bulkRemoveMediaFromTag(tag);
  };
  return (
    <SimpleTooltip tip="从当前标签移除">
      <AsyncButton onClick={removeMediaFromTag} variant="secondary" size="icon">
        <CircleMinusIcon className="text-destructive" />
      </AsyncButton>
    </SimpleTooltip>
  );
});
