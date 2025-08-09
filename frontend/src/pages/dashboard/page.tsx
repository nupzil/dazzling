import { ChevronRightIcon, RefreshCcwIcon } from "lucide-react";
import { useMemo } from "react";
import { MediaType } from "@/api/petstore.ts";
import { useRouterNavigate } from "@/app/navigate.ts";
import { AsyncButton } from "@/components/async-button.tsx";
import { Button } from "@/components/ui/button";
import { useGridColumnsClassName } from "@/config/hooks.ts";
import { ImageGallery, useImageGalleryStore } from "@/features/image-gallery.tsx";
import { ToMediaDetailButton } from "@/features/list/card/to-media-detail-button.tsx";
import { ToSimilarMediaListButton } from "@/features/list/card/to-similar-media-list-button.tsx";
import { ToggleFavoriteButton } from "@/features/list/card/toggle-favorite-button.tsx";
import { useContainerWidth } from "@/features/list/use-container-width.ts";
import { MediaThumb } from "@/features/media-thumb.tsx";
import type { MediaResponse } from "@/global";
import { cn } from "@/lib/utils";
import { useDashboardStore } from "@/pages/dashboard/store";
import { MediaDashboardChart } from "./stats";

export default function Dashboard() {
  // 这个 hooks 是与 下方的 grid 布局是同步的，可以获取当前断点对应的列数，这里我们只显示 2 行
  const { ref, column } = useContainerWidth();
  const jump = useRouterNavigate();
  const gridClassName = useGridColumnsClassName();

  const allImages = useDashboardStore((state) => state.images);
  const allVideos = useDashboardStore((state) => state.videos);
  const useBootstrap = useDashboardStore((state) => state.useBootstrap);
  const refreshRandomMedia = useDashboardStore((state) => state.refreshRandomMedia);
  const openMediaGallery = useImageGalleryStore((state) => state.open);

  useBootstrap();

  // 只显示 2 行
  const images = useMemo(() => allImages.slice(0, column * 2), [allImages, column]);
  const videos = useMemo(() => allVideos.slice(0, column * 2), [allVideos, column]);

  const cardClassName = cn(
    "group relative aspect-[3/4] bg-muted overflow-hidden rounded-xl",
    "flex items-center justify-center text-muted-foreground cursor-pointer",
    "transition-all duration-200 ease-in-out opacity-100 hover:opacity-90",
  );

  const mediaCoverClassName =
    "will-change-transform transition-transform duration-200 ease-in-out group-hover:scale-105";

  return (
    <div ref={ref} className="pt-4 pb-4 md:pb-10 space-y-6">
      <MediaDashboardChart />
      <section>
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl flex font-bold text-primary dark:text-white tracking-tight">Image</h2>
          <div className="flex gap-1">
            <AsyncButton
              size="sm"
              variant="ghost"
              className="text-primary hover:text-primary"
              onClick={() => refreshRandomMedia(MediaType.image)}
            >
              <RefreshCcwIcon className="w-4 h-4 mr-1" />
              Refresh
            </AsyncButton>
            <Button size="sm" variant="ghost" className="text-primary hover:text-primary" onClick={jump.gotoImageList}>
              View More <ChevronRightIcon />
            </Button>
          </div>
        </div>
        <div className={gridClassName}>
          {images.map((item: MediaResponse, index: number) => (
            <div key={item.id} onClick={() => openMediaGallery(images, index)} className={cardClassName}>
              <MediaThumb item={item} className={mediaCoverClassName} />
              <ToMediaDetailButton data={item} />
              <ToggleFavoriteButton data={item} />
              <ToSimilarMediaListButton data={item} />
            </div>
          ))}
        </div>
      </section>
      <section>
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl flex font-bold text-primary dark:text-white tracking-tight">Video</h2>
          <div className="flex gap-1">
            <AsyncButton
              size="sm"
              variant="ghost"
              className="text-primary hover:text-primary"
              onClick={() => refreshRandomMedia(MediaType.video)}
            >
              <RefreshCcwIcon className="w-4 h-4 mr-1" />
              Refresh
            </AsyncButton>
            <Button size="sm" variant="ghost" className="text-primary hover:text-primary" onClick={jump.gotoVideoList}>
              View More <ChevronRightIcon />
            </Button>
          </div>
        </div>

        <div className={gridClassName}>
          {videos.map((item: MediaResponse, index) => (
            <div key={item.id} onClick={() => openMediaGallery(videos, index)} className={cardClassName}>
              <MediaThumb item={item} className={mediaCoverClassName} />
              <ToMediaDetailButton data={item} />
              <ToggleFavoriteButton data={item} />
              <ToSimilarMediaListButton data={item} />
            </div>
          ))}
        </div>
      </section>
      <ImageGallery />
    </div>
  );
}
