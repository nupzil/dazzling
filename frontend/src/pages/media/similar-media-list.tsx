import { EyeIcon } from "lucide-react";
import { memo } from "react";
import { useShallow } from "zustand/shallow";
import { useRouterNavigate } from "@/app/navigate.ts";
import { Button } from "@/components/ui/button";
import { useImageGalleryStore } from "@/features/image-gallery.tsx";
import { ToMediaDetailButton } from "@/features/list/card/to-media-detail-button.tsx";
import { ToSimilarMediaListButton } from "@/features/list/card/to-similar-media-list-button.tsx";
import { ToggleFavoriteButton } from "@/features/list/card/toggle-favorite-button.tsx";
import { MediaThumb } from "@/features/media-thumb.tsx";
import { SimilarInfo } from "@/features/similar-info.tsx";
import { SimilarScoreBadge } from "@/features/similar-score-badge.tsx";
import type { MediaResponse } from "@/global";
import { useMediaDetailStore } from "@/pages/media/store";

export const SimilarMediaList = memo(() => {
  const jump = useRouterNavigate();
  const openMediaGallery = useImageGalleryStore((state) => state.open);
  const { detail, similarityList } = useMediaDetailStore(
    useShallow((state) => ({
      detail: state.detail,
      similarityList: state.similarityList,
    })),
  );

  const onPreview = (index: number) => {
    const items = similarityList.map((val) => val.media);
    openMediaGallery(items, index);
  };

  const onToSimilar = (ev: MouseEvent, detail: MediaResponse) => {
    ev.stopPropagation();
    jump.gotoSimilarMedia(detail);
  };

  return (
    <div className="dark:bg-gray-900 rounded-lg">
      <div className="flex justify-between items-center mb-4">
        <h2 className="text-lg font-semibold text-gray-800 dark:text-gray-200">相似媒体</h2>
        <Button
          size="sm"
          variant="ghost"
          className="text-blue-500 hover:text-blue-700"
          onClick={(ev) => onToSimilar(ev as any, detail!)}
        >
          <EyeIcon className="h-4 w-4 mr-1" /> 查看更多
        </Button>
      </div>
      <div className="grid grid-cols-2 gap-3">
        {similarityList.map((item, index) => (
          <div
            key={item.media.id}
            className="group relative block w-full h-auto cursor-pointer overflow-hidden
                       rounded-md transition-all duration-200 ease-in-out hover:shadow-md border
                       border-transparent hover:border-gray-200 dark:hover:border-gray-700"
          >
            <div className="relative flex aspect-[3/4] overflow-hidden" onClick={() => onPreview(index)}>
              <MediaThumb item={item.media} />
              <SimilarScoreBadge score={item.distance} className="top-2 right-[unset] left-2 " />
              <ToggleFavoriteButton data={item.media} />
              <ToSimilarMediaListButton data={item.media} />
              <ToMediaDetailButton data={item.media} />
            </div>
            <div className="p-2 text-sm">
              <SimilarInfo data={item.media} />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
});
