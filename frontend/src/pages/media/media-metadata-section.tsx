import { EditIcon } from "lucide-react";
import { memo } from "react";
import { AsyncButton } from "@/components/async-button";
import { Skeleton } from "@/components/ui/skeleton";
import {
  EditMediaDescriptionModal,
  useEditMediaDescriptionModalControls,
} from "@/features/modals/edit-media-description-modal.tsx";
import { MediaMetadata } from "@/pages/media/media-metadata.tsx";
import { useMediaDetailStore } from "@/pages/media/store";

export const MediaMetadataSection = memo(() => {
  const detail = useMediaDetailStore((state) => state.detail);
  const reload = useMediaDetailStore((state) => state.reload);
  const { openEditMediaDescriptionModal } = useEditMediaDescriptionModalControls();

  const onEditDescriptionModal = async () => {
    const resp = await openEditMediaDescriptionModal(detail!);
    if (resp === "success") {
      reload();
    }
  };

  return (
    <>
      <div>
        <h2 className="text-lg font-semibold text-gray-800 dark:text-gray-200 mb-4">元数据</h2>
        {detail ? (
          <MediaMetadata data={detail} />
        ) : (
          <div className="flex flex-wrap gap-8">
            <Skeleton className="h-4 w-[43.33%]" />
            <Skeleton className="h-4 w-[43.33%]" />
            <Skeleton className="h-4 w-[43.33%]" />
            <Skeleton className="h-4 w-[43.33%]" />
            <Skeleton className="h-4 w-[43.33%]" />
            <Skeleton className="h-4 w-[43.33%]" />
            <Skeleton className="h-4 w-[43.33%]" />
          </div>
        )}
      </div>

      <div>
        <div className="flex items-center justify-between mb-2">
          <h2 className="text-lg font-semibold text-gray-800 dark:text-gray-200">描述</h2>
          <AsyncButton
            size="sm"
            variant="ghost"
            onClick={onEditDescriptionModal}
            className="text-blue-600 hover:text-blue-700"
          >
            <EditIcon className="w-4 h-4 mr-1" />
            修改描述
          </AsyncButton>
        </div>
        <div className="mt-2 text-gray-600 dark:text-gray-400 leading-relaxed text-sm">
          {detail === null ? (
            <Skeleton className="h-16 w-full" />
          ) : (
            detail.description || <div className="text-sm text-muted-foreground">暂无设置描述</div>
          )}
        </div>
      </div>
      <EditMediaDescriptionModal />
    </>
  );
});
