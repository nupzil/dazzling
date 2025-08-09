import { type MouseEvent, memo } from "react";
import { toastErrorIfNeeded } from "@/api/fetcher.ts";
import { mediaAction } from "@/api/media-action.ts";
import { AnimatedStar } from "@/features/animated-favorite-button.tsx";
import type { MediaResponse } from "@/global.d.ts";

export const ToggleFavoriteButton = memo(({ data }: { data: MediaResponse }) => {
  const handleClick = async (ev: MouseEvent<HTMLDivElement>) => {
    ev.stopPropagation();
    try {
      if (data.isFavorite) {
        data.isFavorite = false;
        await mediaAction.unmarkAsFavorite([data.id]);
      } else {
        data.isFavorite = true;
        await mediaAction.markAsFavorite([data.id]);
      }
    } catch (err) {
      toastErrorIfNeeded(err);
      data.isFavorite = !data.isFavorite;
    }
  };

  return (
    <AnimatedStar
      className="absolute bottom-2 left-2 text-gray-200  hover:text-white p-1.5 rounded-sm hover:bg-black/40 transition cursor-pointer h-8 "
      iconClassName="w-5 h-5"
      isFav={data.isFavorite}
      onClick={handleClick}
    />
  );
});
