import dayjs from "dayjs";
import { memo } from "react";
import { useParams } from "react-router-dom";
import type { GroupStatsResponse } from "@/api/petstore.ts";
import { Skeleton } from "@/components/ui/skeleton";
import { useAllGroups } from "@/stores/use-all-groups.ts";

export const GroupDetailCard = memo(() => {
  const { groupId } = useParams() as { groupId: string };
  const album = useAllGroups().find((val) => val.id === groupId) as GroupStatsResponse | null;

  if (!album)
    return (
      <div className="mb-4 rounded-xl p-4">
        <div className="flex items-center justify-between mb-2">
          <Skeleton className="h-6 w-32 rounded" />
          <Skeleton className="h-4 w-24 rounded" />
        </div>
        <Skeleton className="h-4 w-48 rounded" />
      </div>
    );

  return (
    <div className="mb-4 rounded-xl border p-4 bg-muted">
      <div className="flex items-center justify-between mb-2">
        <h1 className="text-xl font-semibold">{album.name}</h1>
        <span className="hidden md:block text-sm text-muted-foreground">
          创建于 {dayjs(album.createdAt).format("YYYY-MM-DD HH:mm")}
        </span>
      </div>
      {!!album.description && <p className="text-sm text-muted-foreground mb-4">{album.description}</p>}
      <div className="text-sm text-muted-foreground">
        包含 <strong>{album.imageCount}</strong> 张图片，<strong>{album.videoCount}</strong> 个视频
      </div>
    </div>
  );
});
