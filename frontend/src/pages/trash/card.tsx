import { memo } from "react";
import { MediaCard, type MediaCardProps } from "@/features/list/card/card.tsx";
import { formatRemainingDeletionTime } from "@/lib/format.ts";

export const RecycleMediaCard = memo(({ data, ...rest }: Omit<MediaCardProps, "children">) => {
  return (
    <MediaCard data={data} {...rest}>
      <MediaCard.Actions>
        <div className="absolute bottom-4 left-4 ">
          <div className="text-xs text-white mt-1 font-bold">{formatRemainingDeletionTime(data.trashedAt!)}</div>
        </div>
      </MediaCard.Actions>
    </MediaCard>
  );
});
