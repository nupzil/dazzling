import { useEffect } from "react";
import { useShallow } from "zustand/shallow";
import {
  isMobile,
  MEDIA_CARD_CSS_SELECTOR,
  MODAL_OVERLAY_CSS_SELECTOR,
  MODAL_ROOT_CSS_SELECTOR,
} from "@/config/constants.ts";
import { useImageGalleryStore } from "@/features/image-gallery.tsx";
import { selectionStatus } from "@/features/selection/context";
import { useSelectionStore } from "@/features/selection/selection.ts";
import { useRefObject } from "@/hooks/use-ref-object.ts";

// 在 DOM 层面复用更方便
export function useClickSelectionControl() {
  const actions = useSelectionStore(
    useShallow((state) => {
      return {
        addSelection: state.addSelection,
        clearSelection: state.clearSelection,
        selectExclusive: state.selectExclusive,
      };
    }),
  );
  const actionRef = useRefObject(actions);
  const getMediaGalleryInstanceId = useImageGalleryStore((state) => state.getId);

  useEffect(() => {
    const onClick = (e: MouseEvent) => {
      if (isMobile) return;
      if (selectionStatus.isDrag) {
        e.preventDefault();
        return;
      }
      const path = e.composedPath() as HTMLElement[];
      const isInElement = (selector: string) => path.some((el) => el instanceof HTMLElement && el.matches?.(selector));

      const isInCard = isInElement(MEDIA_CARD_CSS_SELECTOR);
      const isInModal = isInElement(MODAL_ROOT_CSS_SELECTOR);
      const isInModalOverlay = isInElement(MODAL_OVERLAY_CSS_SELECTOR);
      const isInGallery = isInElement(`#lg-container-${getMediaGalleryInstanceId()}`);

      if (isInGallery || isInModalOverlay || isInModal) {
        return;
      }

      if (!isInCard) {
        actionRef.current.clearSelection();
      } else {
        const mediaId = path.find((el) => (el as HTMLElement).matches?.(MEDIA_CARD_CSS_SELECTOR))?.dataset.id;
        if (!mediaId) return;
        if (e.shiftKey) {
          actionRef.current.addSelection(mediaId);
        } else {
          actionRef.current.selectExclusive(mediaId);
        }
      }
    };
    window.addEventListener("click", onClick);
    return () => window.removeEventListener("click", onClick);
  }, []);
}
