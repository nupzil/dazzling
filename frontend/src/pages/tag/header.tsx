import dayjs from "dayjs";
import { memo } from "react";
import { useParams } from "react-router-dom";
import type { TagStatsResponse } from "@/api/petstore.ts";
import { Skeleton } from "@/components/ui/skeleton";
import { useAllTags } from "@/stores/use-all-tags.ts";

export const TagDetailCard = memo(() => {
  const { tagId } = useParams() as { tagId: string };
  // 没有一个单独的接口，先展示使用列表接口把
  const detail = useAllTags().find((val) => val.id === tagId) as TagStatsResponse | null;

  if (!detail)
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
        <h1 className="text-xl font-semibold">{detail.name}</h1>
        <span className="hidden md:block text-sm text-muted-foreground">
          创建于 {dayjs(detail.createdAt).format("YYYY-MM-DD HH:mm")}
        </span>
      </div>
      <div className="text-sm text-muted-foreground">
        包含 <strong>{detail.imageCount}</strong> 张图片，<strong>{detail.videoCount}</strong> 个视频
      </div>
    </div>
  );
});
