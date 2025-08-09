import { memo } from "react";
import { MediaCard, type MediaCardProps } from "@/features/list/card/card.tsx";
import { DefaultContextMenu } from "@/features/list/card/context-menu.tsx";
import { DefaultMediaCardInfo } from "@/features/list/card/default-card-info.tsx";
import { ToMediaDetailButton } from "@/features/list/card/to-media-detail-button.tsx";
import { UnmarkFavoriteButton } from "@/pages/favorites/unmark-favorite-button.tsx";

export const FavoriteMediaCard = memo(({ data, ...rest }: Omit<MediaCardProps, "children">) => {
  return (
    <MediaCard data={data} {...rest}>
      <MediaCard.Actions>
        <UnmarkFavoriteButton data={data} />
        <ToMediaDetailButton data={data} />
        <DefaultContextMenu data={data} hiddenDetail />
      </MediaCard.Actions>
      <MediaCard.Content>
        <DefaultMediaCardInfo data={data} />
      </MediaCard.Content>
    </MediaCard>
  );
});
