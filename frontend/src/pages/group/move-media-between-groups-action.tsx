import { ArrowRightIcon } from "lucide-react";
import { memo } from "react";
import { AsyncButton } from "@/components/async-button.tsx";
import { SimpleTooltip } from "@/components/tooltip.tsx";
import type { EntityRef } from "@/global.d.ts";
import { useGroupAction } from "@/pages/group/action.ts";

export const MoveMediaBetweenGroupsActionButton = memo(({ group }: { group: EntityRef }) => {
  const actionRef = useGroupAction();

  const handleClick = async (ev: MouseEvent) => {
    ev.stopPropagation();
    await actionRef.bulkMoveMediaBetweenGroups(group);
  };
  return (
    <SimpleTooltip tip="移动到其他分组">
      <AsyncButton onClick={handleClick} variant="secondary" size="icon">
        <ArrowRightIcon className="text-destructive" />
      </AsyncButton>
    </SimpleTooltip>
  );
});
