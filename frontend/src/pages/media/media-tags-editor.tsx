import { TagIcon } from "lucide-react";
import { memo } from "react";
import { AsyncButton } from "@/components/async-button";
import { Badge } from "@/components/ui/badge";
import { EditMediaTagsModal, useEditMediaTagsModalControls } from "@/features/modals/edit-media-tag-modal.tsx";
import type { EntityRef } from "@/global";
import { useMediaDetailStore } from "@/pages/media/store";

export const MediaTagsEditor = memo(() => {
  const detail = useMediaDetailStore((state) => state.detail);
  const reload = useMediaDetailStore((state) => state.reload);
  const { openEditMediaTagsModal } = useEditMediaTagsModalControls();

  const onEditMediaTag = async () => {
    const resp = await openEditMediaTagsModal(detail!.id, detail!.tags as unknown as EntityRef[]);
    if (resp === "success") await reload();
  };

  return (
    <div>
      <div className="flex items-center justify-between mb-2">
        <h2 className="text-lg font-semibold text-gray-800 dark:text-gray-200">标签</h2>
        <AsyncButton size="sm" variant="ghost" onClick={onEditMediaTag} className="text-blue-600 hover:text-blue-700">
          <TagIcon className="w-4 h-4 mr-1" />
          设置标签
        </AsyncButton>
      </div>
      <div className="flex flex-wrap gap-2">
        {(detail?.tags ?? []).map((tag) => (
          <Badge key={tag.id} variant="secondary" className="bg-blue-50 text-blue-700 cursor-pointer hover:bg-blue-100">
            {tag.name}
          </Badge>
        ))}
      </div>
      {detail && detail.tags.length === 0 && <p className="text-sm text-muted-foreground">暂无设置标签</p>}
      <EditMediaTagsModal />
    </div>
  );
});
