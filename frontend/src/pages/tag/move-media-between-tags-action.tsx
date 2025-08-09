import { ArrowRightIcon } from "lucide-react";
import { memo } from "react";
import { AsyncButton } from "@/components/async-button.tsx";
import { SimpleTooltip } from "@/components/tooltip.tsx";
import type { EntityRef } from "@/global.d.ts";
import { useTagAction } from "@/pages/tag/action.ts";

export const MoveMediaBetweenTagsActionButton = memo(({ tag }: { tag: EntityRef }) => {
  const actionRef = useTagAction();

  const handleClick = async (ev: MouseEvent) => {
    ev.stopPropagation();
    await actionRef.bulkMoveMediaBetweenTags(tag);
  };
  return (
    <SimpleTooltip tip="移动到其他标签">
      <AsyncButton onClick={handleClick} variant="secondary" size="icon">
        <ArrowRightIcon className="text-destructive" />
      </AsyncButton>
    </SimpleTooltip>
  );
});
