import MediaThemeYt from "player.style/yt/react";
import { memo } from "react";
import VideojsVideo from "videojs-video-element/react";
import { Skeleton } from "@/components/ui/skeleton";
import { useImageGalleryStore } from "@/features/image-gallery.tsx";
import { useMediaDetailStore } from "@/pages/media/store";

export const Player = memo(() => {
  const detail = useMediaDetailStore((state) => state.detail);
  const openMediaGallery = useImageGalleryStore((state) => state.open);

  if (detail === null) {
    return <Skeleton className="mt-2 md:aspect-[4/3] rounded-xl" />;
  }

  return (
    <div className="mt-2 md:aspect-[4/3] bg-black flex items-center justify-center overflow-hidden rounded-lg shadow-sm">
      {detail.type === "image" ? (
        <img
          id={detail.id}
          src={detail.image.url}
          alt={detail.image.fileName}
          onClick={() => openMediaGallery([detail!], 0)}
          className="object-contain w-full h-full max-h-full max-w-full cursor-pointer"
        />
      ) : (
        <MediaThemeYt className="w-full h-full">
          <VideojsVideo
            slot="media"
            playsInline
            src={detail.video.url}
            poster={detail.video.coverImage}
            disablePictureInPicture
            crossOrigin="anonymous"
          />
        </MediaThemeYt>
      )}
    </div>
  );
});
