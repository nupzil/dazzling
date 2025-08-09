import { Trash2Icon } from "lucide-react";
import { memo } from "react";
import { AsyncButton } from "@/components/async-button.tsx";
import { SimpleTooltip } from "@/components/tooltip";
import { useMediaActions } from "@/features/actions.ts";

export const MoveToTrashActionButton = memo(() => {
  const actionRef = useMediaActions();

  const moveToTrash = async (ev: MouseEvent) => {
    ev.stopPropagation();
    await actionRef.moveToTrashSelected();
  };
  return (
    <SimpleTooltip tip="移动到回收站">
      <AsyncButton onClick={moveToTrash} variant="destructive" size="icon">
        <Trash2Icon className="w-4 h-4" />
      </AsyncButton>
    </SimpleTooltip>
  );
});
