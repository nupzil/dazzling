import { HeartIcon } from "lucide-react";
import { memo } from "react";
import { AsyncButton } from "@/components/async-button.tsx";
import { SimpleTooltip } from "@/components/tooltip.tsx";
import { useMediaActions } from "@/features/actions.ts";

export const AddToFavoriteActionButton = memo(() => {
  const actionRef = useMediaActions();

  const markAsFavorite = async (ev: MouseEvent) => {
    ev.stopPropagation();
    await actionRef.bulkMarkFavorite();
  };
  return (
    <SimpleTooltip tip="添加到收藏">
      <AsyncButton onClick={markAsFavorite} variant="secondary" size="icon">
        <HeartIcon className="text-red-500" />
      </AsyncButton>
    </SimpleTooltip>
  );
});
