import { motion } from "framer-motion";
import { CheckIcon } from "lucide-react";
import { Children, isValidElement, type MouseEventHandler, memo, type ReactNode, useMemo } from "react";
import { isMobile, MEDIA_CARD_CSS_CLASS } from "@/config/constants.ts";
import { useCardImageAspectRatioClassName } from "@/config/hooks.ts";
import { useSetting } from "@/config/store.ts";
import { useMediaListStore } from "@/features/list/store.ts";
import { MediaThumb } from "@/features/media-thumb.tsx";
import { useSelectionStore } from "@/features/selection/selection.ts";
import type { MediaResponse } from "@/global.d.ts";
import { cn } from "@/lib/utils.ts";

type CardSlotProps = {
  children?: ReactNode;
};

export interface RenderItemProps {
  index: number;
  data: MediaResponse;
}

export interface MediaCardProps extends RenderItemProps {
  children: ReactNode;
  openMediaGallery(index: number): void;
}

type CardComponent = {
  (props: MediaCardProps): ReactNode;
  Actions: (props: CardSlotProps) => ReactNode;
  Metadata: (props: CardSlotProps) => ReactNode;
  Content: (props: CardSlotProps) => ReactNode;
};

export const MediaCard = memo(({ data, index, children, openMediaGallery }: MediaCardProps) => {
  const { actions, metadata, content } = useMemo(() => {
    const childrenArray = Children.toArray(children).filter(isValidElement);

    const actionsSlot = childrenArray.find((child) => child.type === MediaCard.Actions);
    const contentSlot = childrenArray.find((child) => child.type === MediaCard.Content);
    const metadataSlot = childrenArray.find((child) => child.type === MediaCard.Metadata);
    return {
      actions: (actionsSlot?.props as CardSlotProps)?.children,
      metadata: (metadataSlot?.props as CardSlotProps)?.children,
      content: (contentSlot?.props as CardSlotProps)?.children,
    };
  }, [children]);

  const aspectRatioClassName = useCardImageAspectRatioClassName();
  const onlyMediaContent = useSetting((state) => state.mediaCardOnlyContent);
  const isDeleted = useMediaListStore((state) => state.pendingDeletionIds.includes(data.id));
  const isOpen = useMediaListStore((state) => state.contextId === data.id);

  const isSelected = useSelectionStore((state) => state.selected.includes(data.id) || state.isSelectedAll);

  const markAnimationComplete = useMediaListStore((state) => state.markAnimationComplete);

  const click: MouseEventHandler<HTMLDivElement> = (e) => {
    // e.stopPropagation();

    if (isMobile) {
      openMediaGallery(index);
      return;
    }

    // 双击唤出预览
    if (!e.shiftKey && e.detail === 2) {
      // 修复短时间内触发两次 touchSelect 不能正确唤出预览的问题
      requestAnimationFrame(() => openMediaGallery(index));
    }
  };

  const onAnimationComplete = () => {
    if (isDeleted) {
      markAnimationComplete(data.id);
    }
  };

  return (
    <motion.div
      initial
      transition={{ duration: 0.3 }}
      onAnimationComplete={onAnimationComplete}
      animate={isDeleted ? { opacity: 0, scale: 0.5 } : { opacity: 1, scale: 1 }}
      key={data.id}
      data-id={data.id}
      className={cn(
        MEDIA_CARD_CSS_CLASS,
        "flex flex-col overflow-hidden rounded-lg bg-white",
        // 此处的布局大小需要与无限加载中的匹配
        "transition-all duration-75 ease-out shadow-md",
        isSelected ? "ring-3 ring-primary bg-blue-50" : "",
      )}
    >
      <div
        onClick={click}
        data-state={isOpen ? "open" : "close"}
        className={cn("group relative cursor-pointer overflow-hidden rounded-lg", aspectRatioClassName)}
      >
        <MediaThumb
          item={data}
          className="will-change-transform transition-transform duration-200 ease-in-out
           group-da0ta-[state=open]:scale-105 group-ho0ver:scale-105"
        />
        {actions}
        <div
          className={cn(
            "absolute left-2 top-2 flex h-6 w-6 items-center justify-center rounded-full bg-primary text-white",
            "transition-all duration-75",
            isSelected ? "opacity-100" : "opacity-0",
          )}
        >
          <CheckIcon className="h-5 w-5" />
        </div>
      </div>
      {!onlyMediaContent && (
        <div className={cn("text-xs space-y-1 text-gray-600", metadata || content ? "p-2" : "")}>
          {metadata}
          {content}
        </div>
      )}
    </motion.div>
  );
}) as unknown as CardComponent;

// ===================
// 插槽组件（仅作类型标记）
// ===================
MediaCard.Actions = ({ children }: CardSlotProps) => <>{children}</>;
MediaCard.Metadata = ({ children }: CardSlotProps) => <>{children}</>;
MediaCard.Content = ({ children }: CardSlotProps) => <>{children}</>;
