import { memo } from "react";
import { MediaCard, type MediaCardProps } from "@/features/list/card/card.tsx";
import { DefaultMediaCardAction } from "@/features/list/card/default-card-action.tsx";
import { DefaultMediaCardInfo } from "@/features/list/card/default-card-info.tsx";
import { DefaultMediaCardMetadata } from "@/features/list/card/default-card-metadata.tsx";

export const DefaultMediaCard = memo(({ data, ...rest }: Omit<MediaCardProps, "children">) => {
  return (
    <MediaCard data={data} {...rest}>
      <MediaCard.Actions>
        <DefaultMediaCardAction data={data} />
      </MediaCard.Actions>
      <MediaCard.Metadata>
        <DefaultMediaCardMetadata data={data} />
      </MediaCard.Metadata>
      <MediaCard.Content>
        <DefaultMediaCardInfo data={data} />
      </MediaCard.Content>
    </MediaCard>
  );
});
