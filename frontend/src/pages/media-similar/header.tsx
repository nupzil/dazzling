import { memo } from "react";
import { Card } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useImageGalleryStore } from "@/features/image-gallery.tsx";
import { MediaThumb } from "@/features/media-thumb.tsx";
import { MediaMetadata } from "@/pages/media-similar/metadata.tsx";
import { useMediaSimilarListStore } from "@/pages/media-similar/store.ts";

/**
 <div className="border-2 border-dashed rounded-lg h-40 flex items-center justify-center text-muted-foreground">
 <span>请上传图片以进行相似度查询</span>
 </div>

 */
export const SimilarMediaHeader = memo(() => {
  const detail = useMediaSimilarListStore((state) => state.detail);
  const openMediaGallery = useImageGalleryStore((state) => state.open);

  if (!detail) {
    return (
      <div className="p-4 rounded-md">
        <div className="grid grid-cols-1 md:grid-cols-8 gap-4 items-start">
          <Skeleton className="h-[300px] col-span-2 rounded" />
          <Skeleton className="h-[300px] col-span-2 rounded" />
          <Skeleton className="h-[300px] col-span-2 rounded" />
        </div>
      </div>
    );
  }

  return (
    <Card className="bg-white p-4 rounded-md ">
      <div className="grid grid-cols-1 md:grid-cols-[auto_1fr] gap-4 items-start">
        <div
          onClick={() => openMediaGallery([detail], 0)}
          className="h-[300px] aspect-[5/6] relative cursor-pointer rounded-md overflow-hidden"
        >
          <MediaThumb item={detail} />
        </div>
        <MediaMetadata data={detail} />
      </div>
    </Card>
  );
});
