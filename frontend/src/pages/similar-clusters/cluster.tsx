import { PlayIcon } from "lucide-react";
import { memo } from "react";
import { Link } from "react-router-dom";
import type { MediaClusterResponse } from "@/api/petstore.ts";
import { useImageGalleryStore } from "@/features/image-gallery.tsx";
import type { MediaResponse } from "@/global";

const Card = memo(({ data, onClick }: { data: MediaResponse; onClick: () => void }) => {
  return (
    <div
      key={data.id}
      onClick={onClick}
      className="relative w-36 aspect-[3/4] rounded overflow-hidden shrink-0 cursor-pointer"
    >
      <img
        alt=""
        src={data.type === "image" ? data.image.url : data.video.coverImage}
        loading="lazy"
        draggable="false"
        className="object-cover ml-auto mr-auto w-full h-full select-none"
      />
      {data.type === "video" && (
        <div className="absolute inset-0 flex items-center justify-center select-none">
          <div className="bg-black/30 backdrop-blur-sm rounded-full p-2 opacity-80 hover:opacity-100 transition-opacity duration-200">
            <PlayIcon className="h-4 w-4 text-white fill-white" />
          </div>
        </div>
      )}
    </div>
  );
});

const cs =
  "flex items-center justify-center w-36 aspect-[3/4] shrink-0 bg-gray-100 rounded text-sm text-gray-600 cursor-pointer hover:bg-gray-200";

export const MediaCluster = memo(({ group }: { group: MediaClusterResponse }) => {
  const openMediaGallery = useImageGalleryStore((state) => state.open);
  return (
    <div key={group.id} className="bg-white rounded-xl shadow p-4 flex flex-col gap-4">
      <div className="flex items-center justify-between mb-2">
        <Link to={`/similar/${group.id}`} className="text-sm text-gray-500 hover:underline">
          集合 #{group.id}
        </Link>
        <div className="text-xs text-gray-400">共 {group.count} 项</div>
      </div>
      <div className="flex overflow-x-auto gap-2">
        {group.items.map((item, index) => (
          <Card key={item.id} data={item} onClick={() => openMediaGallery(group.items, index)} />
        ))}
        {group.count > group.items.length && (
          <Link to={`/similar/${group.id}`} className={cs}>
            +{group.count - group.items.length}
          </Link>
        )}
      </div>
      <div className="flex justify-end">
        <Link to={`/similar/${group.id}`} className="text-blue-600 text-sm hover:underline cursor-pointer">
          查看详情
        </Link>
      </div>
    </div>
  );
});
