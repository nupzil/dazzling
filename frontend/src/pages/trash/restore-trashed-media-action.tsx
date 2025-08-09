import { RotateCcwIcon } from "lucide-react";
import { memo } from "react";
import { AsyncButton } from "@/components/async-button.tsx";
import { SimpleTooltip } from "@/components/tooltip.tsx";
import { useTrashAction } from "@/pages/trash/action.ts";

export const RestoreTrashedMediaActionButton = memo(() => {
  const actionRef = useTrashAction();

  async function restoreSelected(ev: MouseEvent) {
    ev.stopPropagation();
    await actionRef.restoreFromTrash();
  }

  return (
    <SimpleTooltip tip="还原所选项目">
      <AsyncButton size="icon" variant="secondary" onClick={restoreSelected}>
        <RotateCcwIcon className="text-primary" />
      </AsyncButton>
    </SimpleTooltip>
  );
});
