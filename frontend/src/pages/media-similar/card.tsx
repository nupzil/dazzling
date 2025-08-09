import { memo } from "react";
import type { SimilarityImageResponse, SimilarityVideoResponse } from "@/api/petstore.ts";
import { MediaCard, type MediaCardProps } from "@/features/list/card/card.tsx";
import { DefaultContextMenu } from "@/features/list/card/context-menu.tsx";
import { DefaultMediaCardInfo } from "@/features/list/card/default-card-info.tsx";
import { ToggleFavoriteButton } from "@/features/list/card/toggle-favorite-button.tsx";
import { SimilarInfo } from "@/features/similar-info.tsx";
import { SimilarScoreBadge } from "@/features/similar-score-badge.tsx";

interface SimilarMediaCardProps extends Omit<MediaCardProps, "children" | "data"> {
  data: SimilarityImageResponse | SimilarityVideoResponse;
}

export const SimilarMediaCard = memo(({ data, ...rest }: SimilarMediaCardProps) => {
  return (
    <MediaCard data={data.media} {...rest}>
      <MediaCard.Actions>
        <SimilarScoreBadge score={data.distance} />
        <ToggleFavoriteButton data={data.media} />
        <div className="flex items-center gap-2 absolute right-2 bottom-2">
          <DefaultContextMenu className="relative right-[unset] top-[unset]" data={data.media} />
        </div>
      </MediaCard.Actions>
      <MediaCard.Metadata>
        <SimilarInfo data={data.media} />
      </MediaCard.Metadata>
      <MediaCard.Content>
        <DefaultMediaCardInfo data={data.media} />
      </MediaCard.Content>
    </MediaCard>
  );
});
