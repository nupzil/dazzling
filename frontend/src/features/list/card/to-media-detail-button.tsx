import { InfoIcon } from "lucide-react";
import { type MouseEvent, memo } from "react";
import { useRouterNavigate } from "@/app/navigate.ts";
import type { MediaResponse } from "@/global.d.ts";
import { cn } from "@/lib/utils.ts";

export const ToMediaDetailButton = memo(({ data, className }: { data: MediaResponse; className?: string }) => {
  const jump = useRouterNavigate();
  const handleClick = (ev: MouseEvent<HTMLButtonElement>) => {
    ev.stopPropagation();
    jump.gotoMediaDetail(data);
  };
  return (
    <button
      type="button"
      onClick={handleClick}
      className={cn(
        "absolute bottom-2 right-2 text-gray-200  hover:text-white p-1.5 rounded-sm hover:bg-black/40",
        "transition cursor-pointer opacity-0 group-hover:opacity-100",
        className,
      )}
    >
      <InfoIcon className="w-5 h-5" />
    </button>
  );
});
