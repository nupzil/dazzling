import { FolderPlusIcon } from "lucide-react";
import { memo } from "react";
import { AsyncButton } from "@/components/async-button";
import { Badge } from "@/components/ui/badge";
import { EditMediaGroupModal, useEditMediaGroupsModalControls } from "@/features/modals/edit-media-group-modal.tsx";
import type { EntityRef } from "@/global";
import { useMediaDetailStore } from "@/pages/media/store";

export const MediaGroupEditor = memo(() => {
  const detail = useMediaDetailStore((state) => state.detail);
  const reload = useMediaDetailStore((state) => state.reload);
  const { openEditMediaGroupModal } = useEditMediaGroupsModalControls();
  const onAddMediaToGroup = async () => {
    const resp = await openEditMediaGroupModal(detail!.id, detail!.groups as unknown as EntityRef[]);
    if (resp === "success") await reload();
  };

  return (
    <div>
      <div className="flex items-center justify-between mb-2">
        <h2 className="text-lg font-semibold text-gray-800 dark:text-gray-200">分组</h2>
        <AsyncButton
          onClick={onAddMediaToGroup}
          size="sm"
          variant="ghost"
          className="text-green-600 hover:text-green-700"
        >
          <FolderPlusIcon className="w-4 h-4 mr-1" />
          添加到分组
        </AsyncButton>
      </div>
      <div className="flex flex-wrap gap-2">
        {(detail?.groups ?? []).map((group) => (
          <Badge
            key={group.id}
            variant="secondary"
            className="bg-green-50 text-green-700 cursor-pointer hover:bg-green-100"
          >
            {group.name}
          </Badge>
        ))}
        {detail && detail.groups.length === 0 && <p className="text-sm text-muted-foreground">暂无所属分组</p>}
      </div>

      <EditMediaGroupModal />
    </div>
  );
});
