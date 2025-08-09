import { HeartMinusIcon } from "lucide-react";
import { memo } from "react";
import { AsyncButton } from "@/components/async-button.tsx";
import { SimpleTooltip } from "@/components/tooltip.tsx";
import { useFavoriteAction } from "@/pages/favorites/action.ts";

export const RemoveFromFavoriteActionButton = memo(() => {
  const actionRef = useFavoriteAction();

  const unmarkAsFavorite = async (ev: MouseEvent) => {
    ev.stopPropagation();
    await actionRef.bulkUnmarkFavorite();
  };
  return (
    <SimpleTooltip tip="从收藏中移除">
      <AsyncButton onClick={unmarkAsFavorite} variant="secondary" size="icon">
        <HeartMinusIcon className="text-destructive" />
      </AsyncButton>
    </SimpleTooltip>
  );
});
