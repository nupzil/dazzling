import { EditIcon, MergeIcon, MoreHorizontalIcon, Trash2Icon } from "lucide-react";
import { memo, useCallback } from "react";
import { Link } from "react-router-dom";
import { useShallow } from "zustand/shallow";
import type { TagStatsResponse } from "@/api/petstore.ts";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { useConfirmModalControls } from "@/features/modals/confirm-modal.tsx";
import { useEditTagModalControls } from "@/features/modals/edit-tag-modal.tsx";
import { useMergeTagModalControls } from "@/features/modals/merge-tag-modal.tsx";
import { useRefObject } from "@/hooks/use-ref-object.ts";
import { cn } from "@/lib/utils";
import { useTagListStore } from "@/pages/tags/store";

export const Card = memo(({ item, isPopular }: { item: TagStatsResponse; isPopular: boolean }) => {
  const { openEditTagModal } = useEditTagModalControls();
  const { openMergeTagModal } = useMergeTagModalControls();
  const { openConfirmModal } = useConfirmModalControls();
  const { onDelete, reload } = useTagListStore(
    useShallow((state) => ({
      reload: state.reload,
      onDelete: state.onDelete,
    })),
  );
  // 重命名等会更新 item 的
  const dataRef = useRefObject(item);

  const onEditTag = useCallback(async () => {
    const resp = await openEditTagModal(dataRef.current);
    if (resp === "success") await reload();
  }, []);

  const onMergeTag = useCallback(async () => {
    const resp = await openMergeTagModal([dataRef.current]);
    if (resp === "success") await reload();
  }, []);

  const onDeleteTag = useCallback(async () => {
    const resp = await openConfirmModal(`你确定要删除 "${dataRef.current.name}" 吗？此操作不可撤销`);
    if (resp === "success") {
      await onDelete(item);
      await reload();
    }
  }, []);

  return (
    <div
      key={item.id}
      className={cn(
        "group relative cursor-pointer flex items-center justify-center gap-2 px-4 py-2.5 md:px-10 md:py-2 rounded-full transition",
        isPopular
          ? "border border-red-500 bg-red-50 dark:bg-red-900/30 hover:bg-red-100 dark:hover:bg-red-800/50"
          : "bg-muted hover:bg-accent",
      )}
    >
      <Link to={`/tags/${item.id}`} className="inline-flex items-center gap-1">
        {isPopular && <span>🔥</span>}
        <div className="text-sm font-medium whitespace-nowrap hover:underline inline-flex items-center gap-1">
          {item.name}
          <span className="text-muted-foreground">({item.imageCount + item.videoCount})</span>
        </div>
      </Link>
      <DropdownMenu>
        <DropdownMenuTrigger asChild>
          <button
            onClick={(ev) => ev.stopPropagation()}
            className={cn(
              "hidden md:inline-block absolute right-[10px] top-1/2 -translate-y-1/2",
              "p-1.5 rounded-md cursor-pointer",
              "text-gray-400 hover:text-gray-600 hover:bg-black/10",
              "opacity-0 group-hover:opacity-100 transition-opacity",
              "data-[state=open]:opacity-100 data-[state=open]:bg-black/20 data-[state=open]:text-gray-600",
              "focus:outline-none focus-visible:ring-0 select-none",
            )}
          >
            <MoreHorizontalIcon className="h-3.5 w-3.5" />
          </button>
        </DropdownMenuTrigger>
        <DropdownMenuContent side="right" align="start" onClick={(ev) => ev.stopPropagation()}>
          <DropdownMenuItem onClick={onEditTag} className="cursor-pointer text-sm">
            <EditIcon className="mr-2 h-4 w-4" /> 重命名
          </DropdownMenuItem>
          <DropdownMenuItem onClick={onMergeTag} className="cursor-pointer text-sm">
            <MergeIcon className="mr-2 h-4 w-4" /> 合并到...
          </DropdownMenuItem>
          <DropdownMenuItem onClick={onDeleteTag} className="cursor-pointer text-destructive text-sm">
            <Trash2Icon className="mr-2 h-4 w-4 text-destructive" /> 删除
          </DropdownMenuItem>
        </DropdownMenuContent>
      </DropdownMenu>
    </div>
  );
});
