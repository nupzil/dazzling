import { PlayIcon } from "lucide-react";
import { memo } from "react";
import type { ImageMediaResponse, VideoMediaResponse } from "@/api/petstore.ts";
import { BlurImage } from "@/components/image.tsx";
import { cn } from "@/lib/utils.ts";

interface MediaThumbProps {
  item: ImageMediaResponse | VideoMediaResponse;
  className?: string;
}
export const MediaThumb = memo(({ item, className }: MediaThumbProps) => {
  const url = item.type === "image" ? item.image.url : item.video.coverImage;
  const blurhash = item.type === "image" ? item.image.blurHash : item.video.blurHash;
  return (
    <>
      <BlurImage
        src={url}
        draggable="false"
        alt="media thumb"
        blurhash={blurhash}
        className={cn("object-cover ml-auto mr-auto w-full h-full select-none", className)}
      />
      {item.type === "video" && (
        <div className="absolute inset-0 flex items-center justify-center select-none">
          <div className="bg-black/30 backdrop-blur-sm rounded-full p-3 md:p-4 opacity-80 hover:opacity-100 transition-opacity duration-200">
            <PlayIcon className="h-6 w-6 md:h-8 md:w-8 text-white fill-white" />
          </div>
        </div>
      )}
    </>
  );
});
