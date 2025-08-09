import { memo } from "react";
import { DefaultContextMenu } from "@/features/list/card/context-menu.tsx";
import { ToMediaDetailButton } from "@/features/list/card/to-media-detail-button.tsx";
import { ToggleFavoriteButton } from "@/features/list/card/toggle-favorite-button.tsx";
import type { MediaResponse } from "@/global.d.ts";

export const DefaultMediaCardAction = memo(({ data }: { data: MediaResponse }) => {
  return (
    <>
      <ToggleFavoriteButton data={data} />
      <ToMediaDetailButton data={data} />
      <DefaultContextMenu data={data} hiddenDetail />
    </>
  );
});
