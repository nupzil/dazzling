import { Trash2Icon } from "lucide-react";
import { memo } from "react";
import { AsyncButton } from "@/components/async-button.tsx";
import { SimpleTooltip } from "@/components/tooltip.tsx";
import { useTrashAction } from "@/pages/trash/action.ts";

export const CleanTrashedMediaActionButton = memo(() => {
  const actionRef = useTrashAction();

  async function deleteSelected(ev: MouseEvent) {
    ev.stopPropagation();
    await actionRef.cleanTrash();
  }

  return (
    <SimpleTooltip tip="永久删除（不可恢复）">
      <AsyncButton size="icon" variant="destructive" onClick={deleteSelected}>
        <Trash2Icon />
      </AsyncButton>
    </SimpleTooltip>
  );
});
