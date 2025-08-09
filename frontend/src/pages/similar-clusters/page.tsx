"use client";
import { useShallow } from "zustand/shallow";
import { MediaType, SimilarMethod } from "@/api/petstore.ts";
import { InfiniteLoaderTrigger } from "@/components/infinite-loader-trigger.tsx";
import { ImageGallery } from "@/features/image-gallery.tsx";
import { cn } from "@/lib/utils";
import { MediaCluster } from "@/pages/similar-clusters/cluster";
import { ClusterSkeleton } from "@/pages/similar-clusters/skeleton";
import { useSimilarClustersStore } from "@/pages/similar-clusters/store";

export default function ImageListPage() {
  const { algo, loadMore, isLoading, clusters, mediaType, onAlgoChange, onTypeChange, useBootstrap } =
    useSimilarClustersStore(
      useShallow((state) => ({
        algo: state.algo,
        page: state.page,
        loadMore: state.loadMore,
        clusters: state.clusters,
        isLoading: state.isLoading,
        mediaType: state.mediaType,
        onAlgoChange: state.onAlgoChange,
        onTypeChange: state.onTypeChange,
        useBootstrap: state.useBootstrap,
      })),
    );

  useBootstrap();

  return (
    <div className="py-2 md:py-6">
      <div className="flex flex-wrap gap-4 items-center mb-4 md:mb-6">
        <div className="flex items-center gap-2">
          <span className="text-sm font-medium">算法:</span>
          {[SimilarMethod.phash, SimilarMethod.vgg, SimilarMethod.resnet].map((item) => (
            <button
              key={item}
              onClick={() => algo !== item && onAlgoChange(item)}
              className={cn(
                "px-3 py-1.5 text-sm rounded-md border transition cursor-pointer",
                algo === item
                  ? "bg-primary text-white border-primary shadow"
                  : "bg-muted text-muted-foreground hover:bg-accent hover:text-accent-foreground border-transparent",
              )}
            >
              {item.toUpperCase()}
            </button>
          ))}
        </div>
        <div className="flex items-center gap-2 ml-auto">
          <span className="text-sm font-medium">类型:</span>
          {[MediaType.image, MediaType.video].map((item) => (
            <button
              key={item}
              onClick={() => mediaType !== item && onTypeChange(item)}
              className={cn(
                "px-3 py-1.5 text-sm rounded-md border transition cursor-pointer",
                mediaType === item
                  ? "bg-primary text-white border-primary shadow"
                  : "bg-muted text-muted-foreground hover:bg-accent hover:text-accent-foreground border-transparent",
              )}
            >
              {item}
            </button>
          ))}
        </div>
      </div>
      {isLoading ? (
        <ClusterSkeleton />
      ) : clusters.length === 0 ? (
        <div className="text-center text-gray-400 py-12">
          <p className="text-lg">没有找到相似的{mediaType === MediaType.image ? "图片" : "视频"}集合</p>
          <p className="text-sm mt-1">当前算法（{algo}）下可能未生成对应的相似集合</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 md:gap-6">
          {clusters.map((group) => (
            <MediaCluster key={group.id} group={group} />
          ))}
        </div>
      )}
      <InfiniteLoaderTrigger loadMore={loadMore} hasMore={true} />
      <ImageGallery />
    </div>
  );
}
