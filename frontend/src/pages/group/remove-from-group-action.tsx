import { CircleMinusIcon } from "lucide-react";
import { memo } from "react";
import { AsyncButton } from "@/components/async-button.tsx";
import { SimpleTooltip } from "@/components/tooltip.tsx";
import type { EntityRef } from "@/global.d.ts";
import { useGroupAction } from "@/pages/group/action.ts";

export const RemoveFromGroupActionButton = memo(({ group }: { group: EntityRef }) => {
  const actionRef = useGroupAction();

  const removeMediaFromGroup = async (ev: MouseEvent) => {
    ev.stopPropagation();
    await actionRef.bulkRemoveMediaFromGroup(group);
  };
  return (
    <SimpleTooltip tip="从当前分组移除">
      <AsyncButton onClick={removeMediaFromGroup} variant="secondary" size="icon">
        <CircleMinusIcon className="text-destructive" />
      </AsyncButton>
    </SimpleTooltip>
  );
});
