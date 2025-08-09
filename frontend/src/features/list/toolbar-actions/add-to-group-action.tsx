import { FolderPlusIcon } from "lucide-react";
import { memo } from "react";
import { AsyncButton } from "@/components/async-button.tsx";
import { SimpleTooltip } from "@/components/tooltip.tsx";
import { useMediaActions } from "@/features/actions.ts";

export const AddToGroupActionButton = memo(() => {
  const actionRef = useMediaActions();

  const appendToGroup = async (ev: MouseEvent) => {
    ev.stopPropagation();
    await actionRef.bulkAddGroupsToMedia();
  };
  return (
    <SimpleTooltip tip="添加到分组">
      <AsyncButton onClick={appendToGroup} variant="secondary" size="icon">
        <FolderPlusIcon className="text-primary" />
      </AsyncButton>
    </SimpleTooltip>
  );
});
