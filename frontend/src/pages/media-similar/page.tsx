import { useCallback } from "react";
import { useParams, useSearchParams } from "react-router-dom";
import { useShallow } from "zustand/shallow";
import type { ImageMediaResponse, SimilarMethod, VideoMediaResponse } from "@/api/petstore.ts";
import { useRouterNavigate } from "@/app/navigate.ts";
import { ToggleGroup, ToggleGroupItem } from "@/components/ui/toggle-group";
import { useMediaActionsContext } from "@/features/actions.ts";
import { ImageGallery } from "@/features/image-gallery.tsx";
import { BulkAddMediaToGroupsModal } from "@/features/modals/bulk-add-media-to-groups-modal.tsx";
import { BulkAddTagToMediaModal } from "@/features/modals/bulk-add-tag-to-media-modal.tsx";
import { ConfirmModal } from "@/features/modals/confirm-modal.tsx";
import { EditMediaDescriptionModal } from "@/features/modals/edit-media-description-modal.tsx";
import { EditMediaGroupModal } from "@/features/modals/edit-media-group-modal.tsx";
import { EditMediaTagsModal } from "@/features/modals/edit-media-tag-modal.tsx";
import { useClickSelectionControl } from "@/features/selection/useClickSelectionControl.ts";
import { useKeyboardOverrides, useKeyboardShortcuts } from "@/features/shortcuts/use-keyboard-shortcuts.ts";
import { useRefObject } from "@/hooks/use-ref-object";
import { useStableObject } from "@/hooks/use-stable-object.ts";
import { MediaSimilarGrid } from "@/pages/media-similar/grid.tsx";
import { SimilarMediaHeader } from "@/pages/media-similar/header.tsx";
import { SimilarMediaListToolbar } from "@/pages/media-similar/list-toolbar.tsx";
import { useMediaSimilarListStore } from "@/pages/media-similar/store";

export default function SimilarityPage() {
  const [params] = useSearchParams();
  const { mediaId } = useParams() as { mediaId: string };
  const jump = useRouterNavigate();

  const { detail, items, refresh, algorithm, useBootstrap } = useMediaSimilarListStore(
    useShallow((state) => ({
      items: state.items,
      detail: state.detail,
      refresh: state.refresh,
      algorithm: state.algorithm,
      useBootstrap: state.useBootstrap,
    })),
  );

  const dataRef = useRefObject({ detail, algorithm });

  const onGotoSimilar = useCallback(async (val: ImageMediaResponse | VideoMediaResponse, method?: SimilarMethod) => {
    const algorithm = method || dataRef.current.algorithm;
    jump.gotoSimilarMedia(val, algorithm);
    window.scrollTo({ top: 0, behavior: "smooth" });
  }, []);

  const onAlgorithmChange = useCallback(async (val: SimilarMethod) => {
    if (dataRef.current.detail) {
      await onGotoSimilar(dataRef.current.detail, val);
    }
  }, []);

  useBootstrap(mediaId, params.get("method") as SimilarMethod);

  useClickSelectionControl();

  useMediaActionsContext((ctx) => {
    ctx.refresh = (changes) => refresh(changes.deletedItems);
    return () => {
      ctx.refresh = undefined;
    };
  });

  useKeyboardShortcuts(items.map((val) => val.media));

  useKeyboardOverrides(
    useStableObject({
      // 这个页面没有分页模式切换的功能
      m: null,
    }),
  );

  return (
    <div className="space-y-4 pb-20 pt-6">
      <div className="flex justify-between items-center">
        <h1 className="text-2xl font-bold">媒体相似度查询</h1>
        <ToggleGroup type="single" value={algorithm} onValueChange={onAlgorithmChange}>
          <ToggleGroupItem value="phash">pHash</ToggleGroupItem>
          <ToggleGroupItem value="vgg">VGG</ToggleGroupItem>
          <ToggleGroupItem value="resnet">ResNet</ToggleGroupItem>
        </ToggleGroup>
      </div>
      <SimilarMediaHeader />
      <SimilarMediaListToolbar />
      <MediaSimilarGrid />
      <ImageGallery />
      <ConfirmModal />
      <BulkAddTagToMediaModal />
      <BulkAddMediaToGroupsModal />
      <EditMediaDescriptionModal />
      <EditMediaGroupModal />
      <EditMediaTagsModal />
    </div>
  );
}
