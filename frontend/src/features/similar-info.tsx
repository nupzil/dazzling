import { memo } from "react";
import type { MediaResponse } from "@/global.d.ts";
import { formatBytes, formatDuration } from "@/lib/format.ts";

export const SimilarInfo = memo(({ data }: { data: MediaResponse }) => {
  const fileSize = data.type === "image" ? data.image.fileSize : data.video.fileSize;
  const sharpnessScore = data.type === "image" ? data.image.sharpnessScore : data.video.sharpnessScore;
  return (
    <div className="text-gray-600 dark:text-gray-400 text-xs flex flex-wrap gap-x-3 gap-y-1">
      <span>文件大小: {formatBytes(fileSize)}</span>
      {data.type === "video" && <span>视频时长: {formatDuration(data.video.duration)}</span>}
      <span>清晰度: {sharpnessScore.toFixed(2)}</span>
    </div>
  );
});
