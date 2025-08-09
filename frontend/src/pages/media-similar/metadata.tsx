import type { ImageMediaResponse, VideoMediaResponse } from "@/api/petstore.ts";
import { CopyText } from "@/components/copy-text.tsx";
import { formatBytes, formatDuration } from "@/lib/format";

export function MediaMetadata({ data }: { data: ImageMediaResponse | VideoMediaResponse }) {
  const media = data.type === "image" ? data.image : data.video;
  return (
    <div className="flex flex-wrap gap-4 text-sm text-gray-700 dark:text-gray-300">
      <div className="col-span:1 space-y-3 whitespace-nowrap">
        <p>
          <span className="font-medium text-gray-900 dark:text-gray-100">文件名称：</span> {media.fileName}
        </p>
        <p>
          <span className="font-medium text-gray-900 dark:text-gray-100">文件大小：</span>
          {formatBytes(media.fileSize)}
        </p>
        <p>
          <span className="font-medium text-gray-900 dark:text-gray-100">文件类型：</span>
          {media.mimeType} ({media.extension})
        </p>
        <p>
          <span className="font-medium text-gray-900 dark:text-gray-100">创建时间：</span>
          {new Date(data.createdAt).toLocaleString()}
        </p>
      </div>
      <div className="col-span:1 space-y-3 whitespace-nowrap">
        <p>
          <span className="font-medium text-gray-900 dark:text-gray-100">SHA1：</span>
          <span className="font-mono text-xs break-all inline-flex items-center gap-2">
            {media.sha1}
            <CopyText text={media.sha1} />
          </span>
        </p>
        <p>
          <span className="font-medium text-gray-900 dark:text-gray-100">分辨率：</span>
          {media.width}x{media.height} ({media.resolution})
        </p>
        <p>
          <span className="font-medium text-gray-900 dark:text-gray-100">清晰度评分：</span>
          <span className="text-xs">{media.sharpnessScore.toFixed(2)}</span>
        </p>
        {data.type === "video" && (
          <>
            <p>
              <span className="font-medium text-gray-900 dark:text-gray-100">时长：</span>{" "}
              {formatDuration(data.video.duration)}
            </p>
            <p>
              <span className="font-medium text-gray-900 dark:text-gray-100">帧率：</span> {data.video.frameRate} fps
            </p>
            <p>
              <span className="font-medium text-gray-900 dark:text-gray-100">编码：</span> {data.video.codec}
            </p>
          </>
        )}
      </div>
    </div>
  );
}
