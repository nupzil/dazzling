import { motion } from "framer-motion";
import { EditIcon, FolderOpenIcon, ImageIcon, MoreHorizontalIcon, Trash2Icon, VideoIcon } from "lucide-react";
import { memo, useCallback, useState } from "react";
import type { GroupStatsResponse } from "@/api/petstore.ts";
import { useRouterNavigate } from "@/app/navigate.ts";
import { Badge } from "@/components/ui/badge";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { useConfirmModalControls } from "@/features/modals/confirm-modal.tsx";

const GroupCover = memo(({ data }: { data: GroupStatsResponse }) => {
  const { name, videoCount, imageCount, coverUrl } = data;
  return (
    <div className="bg-gray-100 relative overflow-hidden">
      <div className="aspect-[3/3]">
        {coverUrl ? (
          <img
            alt={name}
            src={coverUrl}
            className="w-full h-full object-cover group-hover:scale-105 group-data-[state=open]:scale-105 transition-transform duration-200"
          />
        ) : (
          <div className="w-full h-full flex items-center justify-center bg-gradient-to-br from-gray-100 to-gray-200">
            <FolderOpenIcon className="h-12 w-12 text-gray-400" />
          </div>
        )}
      </div>
      <div className="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-black/60 to-transparent p-3">
        <div className="flex gap-2 text-white text-sm">
          <div className="flex items-center gap-1">
            <ImageIcon className="h-4 w-4" />
            <span>{imageCount}</span>
          </div>
          <div className="flex items-center gap-1">
            <VideoIcon className="h-4 w-4" />
            <span>{videoCount}</span>
          </div>
        </div>
      </div>
    </div>
  );
});

const GroupCardDescription = memo(({ data }: { data: GroupStatsResponse }) => {
  const jump = useRouterNavigate();
  const { description, createdAt, videoCount, imageCount, name } = data;
  return (
    <div className="p-4">
      <h3
        onClick={() => jump.gotoGroupMedias(data)}
        className="font-semibold text-lg mb-1 hover:text-primary transition-colors truncate"
      >
        {name}
      </h3>

      {description && <p className="text-sm text-muted-foreground mb-3 line-clamp-2">{description}</p>}

      <div className="flex items-center justify-between">
        <div className="text-xs text-muted-foreground">{new Date(createdAt).toLocaleDateString()}</div>
        <Badge variant="secondary" className="text-xs">
          {imageCount + videoCount} 项
        </Badge>
      </div>
    </div>
  );
});

interface GroupCardProps {
  data: GroupStatsResponse;
  onEdit: (item: GroupStatsResponse) => Promise<void>;
  onDelete: (item: GroupStatsResponse) => Promise<void>;
}

export const GroupCard = ({ data, onEdit, onDelete }: GroupCardProps) => {
  const jump = useRouterNavigate();
  const [open, setOpen] = useState(false);
  const [deleted, setDeleted] = useState(false);
  const { openConfirmModal } = useConfirmModalControls();

  const onDeleteTag = useCallback(async (item: GroupStatsResponse) => {
    // 内部需要处理 reload
    await onDelete(item);
  }, []);

  const onMarkDeleted = useCallback(async (item: GroupStatsResponse) => {
    const resp = await openConfirmModal(`你确定要删除 "${item.name}" 吗？此操作不可撤销`);
    if (resp === "success") {
      setDeleted(true);
    }
  }, []);

  // 使用 Link 拖拽结束时无法阻止默认事件
  return (
    <motion.div
      layout
      initial={false}
      transition={{ duration: 0.3 }}
      animate={deleted ? { opacity: 0, scale: 0.5 } : { opacity: 1, scale: 1 }}
      className="h-full"
      onAnimationComplete={() => onDeleteTag(data)}
    >
      <div
        data-state={open ? "open" : "close"}
        className="group relative bg-white rounded-md md:rounded-xl h-full border transition-all duration-200 overflow-hidden
                  cursor-move hover:shadow-md data-[state=open]:shadow-md"
      >
        <div onClick={() => jump.gotoGroupMedias(data)}>
          <GroupCover data={data} />
        </div>
        <GroupCardDescription data={data} />
        <div className="absolute top-3 right-3 z-10 opacity-0 group-hover:opacity-100 group-data-[state=open]:opacity-100 transition-opacity">
          <DropdownMenu open={open} onOpenChange={setOpen}>
            <DropdownMenuTrigger asChild>
              <button
                type="button"
                className="relative h-8 w-8 rounded-md opacity-0
                           group-hover:opacity-100 hover:bg-black/30
                           data-[state=open]:opacity-100 data-[state=open]:bg-black/30
                           cursor-pointer text-white flex items-center justify-center
                           transition-all duration-200 focus:outline-none focus-visible:ring-0"
              >
                <MoreHorizontalIcon className="h-5 w-5" />
              </button>
            </DropdownMenuTrigger>
            <DropdownMenuContent alignOffset={10} align="start">
              <DropdownMenuItem onClick={() => onEdit(data)} className="cursor-pointer">
                <EditIcon className="mr-2 h-4 w-4" /> 编辑
              </DropdownMenuItem>
              {/*<DropdownMenuItem onClick={() => onMarkDeleted(data)} className="cursor-pointer text-destructive">*/}
              {/*  <EraserIcon className="mr-2 h-4 w-4 text-destructive"/> 清空*/}
              {/*</DropdownMenuItem>*/}
              <DropdownMenuItem onClick={() => onMarkDeleted(data)} className="cursor-pointer text-destructive">
                <Trash2Icon className="mr-2 h-4 w-4 text-destructive" /> 删除
              </DropdownMenuItem>
            </DropdownMenuContent>
          </DropdownMenu>
        </div>
      </div>
    </motion.div>
  );
};
