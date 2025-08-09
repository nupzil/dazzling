import { memo } from "react";
import { Skeleton } from "@/components/ui/skeleton";
import {
  MAGIC_CARD_HEIGHT_CLASSNAME,
  useCardImageAspectRatioClassName,
  useGridColumnsClassName,
} from "@/config/hooks.ts";
import { useSetting } from "@/config/store.ts";
import { cn } from "@/lib/utils.ts";

export const MediaListSkeleton = memo(() => {
  const gridClassName = useGridColumnsClassName();
  const aspectRatioClassName = useCardImageAspectRatioClassName();
  const pageSize = useSetting((state) => state.pageSize);
  const data = Array.from({ length: pageSize }, (_, i) => i + 1);

  return (
    <div className={gridClassName}>
      {data.map((v) => (
        <div key={v}>
          <Skeleton className={cn("w-full rounded-md", aspectRatioClassName)} />
          <Skeleton className={`w-full ${MAGIC_CARD_HEIGHT_CLASSNAME}`} />
        </div>
      ))}
    </div>
  );
});
