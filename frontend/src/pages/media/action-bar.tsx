import { saveAs } from "file-saver";
import { DownloadIcon, Trash2Icon } from "lucide-react";
import { memo } from "react";
import { useNavigate } from "react-router-dom";
import { toastErrorIfNeeded } from "@/api/fetcher.ts";
import { mediaAction } from "@/api/media-action.ts";
import { AsyncButton } from "@/components/async-button";
import { Button } from "@/components/ui/button";
import { AnimatedStar } from "@/features/animated-favorite-button.tsx";
import { useMediaDetailStore } from "@/pages/media/store";

export const ActionBar = memo(() => {
  const navigate = useNavigate();
  const detail = useMediaDetailStore((state) => state.detail);

  const onDownload = () => {
    if (detail === null) return;
    if (detail.type === "image") {
      saveAs(detail.image.url, detail.image.fileName || detail.id + "." + detail.image.extension);
    } else {
      saveAs(detail.video.url, detail.video.fileName || detail.id + "." + detail.video.extension);
    }
  };

  const onToggleFavorite = async () => {
    try {
      if (detail === null) return;
      if (detail.isFavorite) {
        detail.isFavorite = false;
        await mediaAction.unmarkAsFavorite([detail.id]);
      } else {
        detail.isFavorite = true;
        await mediaAction.markAsFavorite([detail.id]);
      }
    } catch (e) {
      toastErrorIfNeeded(e);
    }
  };

  const onDelete = async () => {
    try {
      if (detail === null) return;
      await mediaAction.moveToTrash([detail.id]);
      navigate(-1);
    } catch (e) {
      toastErrorIfNeeded(e);
    }
  };

  return (
    <div className="flex justify-end gap-4">
      <Button onClick={onDownload} variant="outline" size="icon" className="p-1.5 h-auto">
        <DownloadIcon className="h-8 w-8" />
      </Button>
      <AnimatedStar
        iconClassName="w-5 h-5"
        onClick={onToggleFavorite}
        isFav={detail?.isFavorite ?? false}
        className="rounded-md text-sm transition-all outline-none p-2 size-9 cursor-pointer text-red-500 border bg-background shadow-xs hover:bg-accent"
      />
      <AsyncButton onClick={onDelete} variant="destructive" size="icon" className="p-1.5 h-auto ">
        <Trash2Icon className="h-5 w-5" />
      </AsyncButton>
    </div>
  );
});
