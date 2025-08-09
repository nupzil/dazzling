import { type MouseEvent, memo } from "react";
import { AnimatedStar } from "@/features/animated-favorite-button.tsx";
import type { MediaResponse } from "@/global.d.ts";
import { useFavoriteAction } from "@/pages/favorites/action.ts";

// 用于收藏列表页面，是删除语义，先不考虑加确认弹窗
export const UnmarkFavoriteButton = memo(({ data }: { data: MediaResponse }) => {
  const actionRef = useFavoriteAction();

  const handleClick = async (ev: MouseEvent<HTMLDivElement>) => {
    ev.stopPropagation();
    await actionRef.unmarkFavorite(data);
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
