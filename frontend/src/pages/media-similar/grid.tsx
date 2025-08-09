import { AnimatePresence } from "framer-motion";
import { memo, useCallback, useMemo } from "react";
import { MEDIA_LIST_CSS_CLASS } from "@/config/constants.ts";
import { useGridColumnsClassName } from "@/config/hooks.ts";
import { useImageGalleryStore } from "@/features/image-gallery.tsx";
import { SelectionBox } from "@/features/selection/SelectionBox.tsx";
import { useRefObject } from "@/hooks/use-ref-object.ts";
import { cn } from "@/lib/utils.ts";
import { SimilarMediaCard } from "@/pages/media-similar/card.tsx";
import { useMediaSimilarListStore } from "@/pages/media-similar/store.ts";

export const MediaSimilarGrid = memo(() => {
  const gridClassName = useGridColumnsClassName();

  const openMediaGallery = useImageGalleryStore((state) => state.open);

  const items = useMediaSimilarListStore((state) => state.items);

  const dataRef = useRefObject(items);

  const onOpenMediaGallery = useCallback(async (index: number) => {
    openMediaGallery(
      dataRef.current.map((val) => val.media),
      index,
    );
  }, []);

  const medias = useMemo(() => items.map((val) => val.media), [items]);

  return (
    <div className={cn(MEDIA_LIST_CSS_CLASS, "relative")}>
      <AnimatePresence>
        <div className={gridClassName}>
          {items.map((item, index) => (
            <SimilarMediaCard key={item.media.id} data={item} index={index} openMediaGallery={onOpenMediaGallery} />
          ))}
        </div>
      </AnimatePresence>
      <SelectionBox data={medias} />
    </div>
  );
});
