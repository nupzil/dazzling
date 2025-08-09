import { AnimatePresence } from "framer-motion";
import { memo, useCallback } from "react";
import { useShallow } from "zustand/shallow";
import { MEDIA_LIST_CSS_CLASS } from "@/config/constants.ts";
import { GridPagingMode } from "@/config/enums.ts";
import { ImageGallery, useImageGalleryStore } from "@/features/image-gallery.tsx";
import type { RenderItemProps } from "@/features/list/card/card.tsx";
import { DefaultMediaCard } from "@/features/list/default-media-card.tsx";
import { MediaListSkeleton } from "@/features/list/list-skeleton.tsx";
import { MediaGridView } from "@/features/list/media-grid-view.tsx";
import { useMediaListStore } from "@/features/list/store.ts";
import { VirtualGrid } from "@/features/list/virtual-grid.tsx";
import { BulkAddMediaToGroupsModal } from "@/features/modals/bulk-add-media-to-groups-modal.tsx";
import { BulkAddTagToMediaModal } from "@/features/modals/bulk-add-tag-to-media-modal.tsx";
import { ConfirmModal } from "@/features/modals/confirm-modal.tsx";
import { EditMediaDescriptionModal } from "@/features/modals/edit-media-description-modal.tsx";
import { EditMediaGroupModal } from "@/features/modals/edit-media-group-modal.tsx";
import { EditMediaTagsModal } from "@/features/modals/edit-media-tag-modal.tsx";
import { SelectionBox } from "@/features/selection/SelectionBox.tsx";
import { useClickSelectionControl } from "@/features/selection/useClickSelectionControl.ts";
import { useKeyboardShortcuts } from "@/features/shortcuts/use-keyboard-shortcuts.ts";
import type { MediaResponse } from "@/global";
import { useRefObject } from "@/hooks/use-ref-object";
import { cn } from "@/lib/utils.ts";

interface MediaLayoutSwitcherProps {
  renderItem?: typeof DefaultMediaCard;
}

export const MediaLayoutSwitcher = memo((props: MediaLayoutSwitcherProps) => {
  const { renderItem: RenderItem = DefaultMediaCard } = props;
  const { page, total, pageSize, mode, isFirstLoading, items, loadNextPage } = useMediaListStore(
    useShallow((state) => ({
      page: state.page,
      mode: state.mode,
      total: state.total,
      items: state.items,
      pageSize: state.pageSize,
      loadNextPage: state.loadNext,
      isFirstLoading: state.isFirstLoading,
    })),
  );
  const dataRef = useRefObject(items);
  const openMediaGallery = useImageGalleryStore((state) => state.open);

  // grid 模式的页码切换
  const onGridPageChange = useCallback(
    async (index: number | null) => {
      await loadNextPage(index);
    },
    [loadNextPage],
  );

  // 无限滚动模式的加载下一页
  const onMasonryLoadNext = useCallback(async () => {
    await loadNextPage(null);
  }, [loadNextPage]);

  const onOpenMediaGallery = useCallback(async (index: number) => {
    openMediaGallery(dataRef.current, index);
  }, []);

  const renderItem = useCallback(({ data, index }: RenderItemProps) => {
    return <RenderItem data={data} index={index} openMediaGallery={onOpenMediaGallery} />;
  }, []);

  useClickSelectionControl();
  useKeyboardShortcuts(items);

  if (isFirstLoading) {
    return <MediaListSkeleton />;
  }

  return (
    <>
      <div className={cn(MEDIA_LIST_CSS_CLASS, "relative")}>
        <AnimatePresence>
          {mode === GridPagingMode.Paginated && (
            <MediaGridView
              page={page}
              items={items}
              total={total}
              pageSize={pageSize}
              renderItem={renderItem}
              onPageChange={onGridPageChange}
            />
          )}

          {mode === GridPagingMode.Virtual && (
            <VirtualGrid<MediaResponse>
              items={items}
              hasMore={true}
              renderItem={renderItem}
              loadMore={onMasonryLoadNext}
            />
          )}
        </AnimatePresence>
        <SelectionBox data={items} />
      </div>

      <ImageGallery />
      <BulkAddMediaToGroupsModal />
      <BulkAddTagToMediaModal />
      <ConfirmModal />
      <EditMediaDescriptionModal />
      <EditMediaGroupModal />
      <EditMediaTagsModal />
    </>
  );
});
