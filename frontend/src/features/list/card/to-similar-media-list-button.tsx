import { SearchIcon } from "lucide-react";
import { type MouseEvent, memo } from "react";
import { useRouterNavigate } from "@/app/navigate.ts";
import type { MediaResponse } from "@/global.d.ts";
import { cn } from "@/lib/utils.ts";

export const ToSimilarMediaListButton = memo(({ data, className }: { data: MediaResponse; className?: string }) => {
  const jump = useRouterNavigate();
  const handleClick = (ev: MouseEvent<HTMLButtonElement>) => {
    ev.stopPropagation();
    jump.gotoSimilarMedia(data);
  };
  return (
    <button
      type="button"
      onClick={handleClick}
      className={cn(
        "absolute top-2 right-2 text-gray-200  hover:text-white p-1.5 rounded-sm hover:bg-black/40",
        "transition cursor-pointer opacity-0 group-hover:opacity-100",
        className,
      )}
    >
      <SearchIcon className="w-5 h-5" />
    </button>
  );
});
