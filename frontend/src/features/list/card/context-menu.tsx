import { EditIcon, FolderPlusIcon, InfoIcon, MoreHorizontalIcon, SearchIcon, TagIcon, Trash2Icon } from "lucide-react";
import { type MouseEvent, memo } from "react";
import { useShallow } from "zustand/shallow";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { useMediaActions } from "@/features/actions.ts";
import { useMediaListStore } from "@/features/list/store.ts";
import type { MediaResponse } from "@/global";
import { cn } from "@/lib/utils.ts";

interface DefaultContextMenuProps {
  // 主要用于覆盖定位样式
  className?: string;
  data: MediaResponse;
  hiddenDetail?: boolean;
  hideSimilarMediaPortals?: boolean;
}

export const DefaultContextMenu = memo((props: DefaultContextMenuProps) => {
  const { data, className, hideSimilarMediaPortals, hiddenDetail } = props;
  const actionRef = useMediaActions();

  const { isOpen, updateContextValue } = useMediaListStore(
    useShallow((state) => ({
      isOpen: state.contextId === data.id,
      updateContextValue: state.updateContextValue,
    })),
  );

  const onEditDescriptionModal = async (ev: MouseEvent<HTMLDivElement>) => {
    ev.stopPropagation();
    await actionRef.editMediaDescription(data);
  };

  const onEditMediaGroup = async (ev: MouseEvent<HTMLDivElement>) => {
    ev.stopPropagation();
    await actionRef.editMediaGroups(data);
  };

  const onEditMediaTag = async (ev: MouseEvent<HTMLDivElement>) => {
    ev.stopPropagation();
    await actionRef.editMediaTags(data);
  };

  const moveToTrash = async (ev: MouseEvent<HTMLDivElement>) => {
    ev.stopPropagation();
    await actionRef.moveToTrash(data);
  };

  const toDetail = (ev: MouseEvent<HTMLDivElement>) => {
    ev.stopPropagation();
    actionRef.goToMediaDetail(data);
  };
  const toSimilarMedia = (ev: MouseEvent<HTMLDivElement>) => {
    ev.stopPropagation();
    actionRef.goToSimilarMediaView(data);
  };

  return (
    <div
      className={cn(
        "absolute z-10 opacity-0 group-hover:opacity-100 group-data-[state=open]:opacity-100 transition-opacity",
        className ?? "top-2 right-2",
      )}
    >
      <DropdownMenu open={isOpen} onOpenChange={(flag) => updateContextValue("contextId", flag ? data.id : "")}>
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
          <DropdownMenuItem onClick={onEditDescriptionModal} className="cursor-pointer">
            <EditIcon className="h-4 w-4 mr-2" /> 编辑
          </DropdownMenuItem>
          <DropdownMenuItem onClick={onEditMediaTag} className="cursor-pointer">
            <TagIcon className="w-4 h-4 mr-2" /> 设置标签
          </DropdownMenuItem>
          <DropdownMenuItem onClick={onEditMediaGroup} className="cursor-pointer">
            <FolderPlusIcon className="w-4 h-4 mr-2" /> 设置分组
          </DropdownMenuItem>
          {!hiddenDetail && (
            <DropdownMenuItem onClick={toDetail} className="cursor-pointer">
              <InfoIcon className="w-4 h-4 mr-2" /> 进入详情
            </DropdownMenuItem>
          )}
          {!hideSimilarMediaPortals && (
            <DropdownMenuItem onClick={toSimilarMedia} className="cursor-pointer">
              <SearchIcon className="w-4 h-4 mr-2" /> 相似媒体
            </DropdownMenuItem>
          )}
          <DropdownMenuSeparator />
          <DropdownMenuItem onClick={moveToTrash} className="cursor-pointer text-destructive">
            <Trash2Icon className="mr-2 h-4 w-4 text-destructive" /> 删除
          </DropdownMenuItem>
        </DropdownMenuContent>
      </DropdownMenu>
    </div>
  );
});
