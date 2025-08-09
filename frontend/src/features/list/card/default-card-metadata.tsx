import dayjs from "dayjs";
import { memo } from "react";
import type {
  ImageMediaSortField,
  ImageResponse,
  MediaSortField,
  VideoMediaSortField,
  VideoResponse,
} from "@/api/petstore.ts";
import { useMediaListStore } from "@/features/list/store.ts";
import type { MediaResponse } from "@/global.d.ts";
import { formatBytes, formatDuration } from "@/lib/format.ts";

type SortField = MediaSortField | ImageMediaSortField | VideoMediaSortField;

export function formatMediaSortInfo(item: MediaResponse, field: SortField) {
  const media: ImageResponse | VideoResponse = item.type === "video" ? item.video : item.image;
  switch (field) {
    case "created_at":
      return `入库时间: ${dayjs(item.createdAt).format("YYYY-MM-DD HH:mm")}`;
    case "duration":
      return `视频时长: ${formatDuration((media as VideoResponse).duration)}`;
    case "file_size":
      return `文件大小: ${formatBytes(media.fileSize)}`;
    case "width":
      return `分辨率: ${media.width}/${media.height}（${media.resolution}）`;
  }
}

export const DefaultMediaCardMetadata = memo(({ data }: { data: MediaResponse }) => {
  const sortField = useMediaListStore((state) => state.query.orderBy?.field ?? ("created_at" as SortField));
  return (
    <div className="flex flex-wrap gap-x-3 gap-y-1 text-xs">
      <span className="py-0.5">{formatMediaSortInfo(data, sortField)}</span>
    </div>
  );
});
