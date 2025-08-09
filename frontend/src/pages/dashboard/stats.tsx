import { memo } from "react";
import { useRouterNavigate } from "@/app/navigate.ts";
import { formatBytes, formatDuration } from "@/lib/format";
import { useDashboardStore } from "@/pages/dashboard/store";

export const MediaDashboardChart = memo(() => {
  const stats = useDashboardStore((state) => state.stats);

  const maxAllowedDiskSpace = stats.totalImageSize + stats.totalVideoSize + stats.diskAvailable;
  const totalMedia = stats.totalImageCount + stats.totalVideoCount;
  const totalDiskUsage = formatBytes(stats.totalImageSize + stats.totalVideoSize);
  const diskUsagePercentage = (((stats.totalImageSize + stats.totalVideoSize) / maxAllowedDiskSpace) * 100).toFixed(1);

  const combineResolutions = (imageRes: [string, number][], videoRes: [string, number][]) => {
    const combined: Record<string, number> = {};
    imageRes.forEach(([res, count]) => {
      combined[res] = (combined[res] || 0) + count;
    });
    videoRes.forEach(([res, count]) => {
      combined[res] = (combined[res] || 0) + count;
    });

    // 排序，保持显示顺序，或者按数量排序
    const sortedKeys = Object.keys(combined).sort((a, b) => {
      // 定义排序优先级，例如 480p, 720p, 1080p, 2K, 4K
      const order: Record<string, number> = { "480p": 1, "720p": 2, "1080p": 3, "2K": 4, "4k": 5, "8k": 6 };
      return (order[a] || 99) - (order[b] || 99);
    });

    const totalCombined = Object.values(combined).reduce((sum, val) => sum + val, 0);

    return sortedKeys.map((key) => ({
      resolution: key,
      count: combined[key],
      percentage: totalCombined > 0 ? ((combined[key] / totalCombined) * 100).toFixed(1) : 0,
    }));
  };

  const jump = useRouterNavigate();

  return (
    <div className="flex flex-col gap-4 md:gap-8 w-full max-w-7xl mx-auto p-2 md:p-4 bg-gray-50 text-gray-800 rounded-xl font-sans mb-6">
      <div className="gap-4 md:gap-8 grid md:grid-cols-3 items-stretch">
        <div
          className="flex flex-col justify-center bg-gradient-to-br from-blue-400 to-green-500 text-white
                    p-4 rounded-lg md:rounded-2xl shadow-lg transform hover:scale-[1.02] hover:shadow-xl
                    hover:brightness-110 relative overflow-hidden transition-all duration-300 ease-in-out text-center group"
        >
          <p className="text-5xl md:text-7xl font-extrabold mb-2 drop-shadow-lg leading-none">{totalMedia}</p>
          <p className="text-xl md:text-2xl font-semibold opacity-95">媒体文件总数</p>
          <div className="text-base mt-2 flex justify-center space-x-4">
            <span
              className="text-white font-bold underline underline-offset-2 hover:text-white/95 hover:drop-shadow-lg cursor-pointer transition-all duration-200"
              onClick={() => jump.gotoImageList()}
            >
              {stats.totalImageCount} 图片
            </span>
            <span>/</span>
            <span
              className="text-white font-bold underline underline-offset-2 hover:text-white/95 hover:drop-shadow-lg cursor-pointer transition-all duration-200"
              onClick={() => jump.gotoVideoList()}
            >
              {stats.totalVideoCount} 视频
            </span>
          </div>
        </div>

        <div
          className="bg-white p-4 rounded-lg md:rounded-2xl shadow-lg transform hover:scale-[1.02]
          transition duration-300 ease-in-out text-center col-span-1 md:col-span-2
          flex flex-col justify-between border border-gray-100"
        >
          <div>
            <p className="text-4xl md:text-6xl font-extrabold text-indigo-700 mb-4">{totalDiskUsage}</p>
            <p className="text-xl md:text-2xl font-semibold text-gray-700 mb-5">已使用存储空间</p>
          </div>
          <div className="w-full bg-gray-200 rounded-full h-4 relative mb-2">
            <div
              className="bg-purple-600 h-4 rounded-full transition-all duration-500 ease-out"
              style={{ width: `${diskUsagePercentage}%` }}
            />
            <span className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 text-sm font-semibold text-gray-800">
              {diskUsagePercentage}%
            </span>
          </div>
          <div className="flex justify-between text-base text-gray-600 mt-3 font-medium">
            <div>
              可用: <span className="font-bold text-green-500">{formatBytes(stats.diskAvailable)}</span>
            </div>
            <div>
              总上限: <span className="font-bold text-gray-700">{formatBytes(maxAllowedDiskSpace)}</span>
            </div>
          </div>
          <div className="grid grid-cols-2 text-base text-gray-600 mt-5 font-medium">
            <div>
              图片占用: <span className="font-bold text-indigo-500">{formatBytes(stats.totalImageSize)}</span>
            </div>
            <div>
              视频占用: <span className="font-bold text-purple-500">{formatBytes(stats.totalVideoSize)}</span>
            </div>
          </div>
        </div>
      </div>

      <div className="gap-4 md:gap-8 grid md:grid-cols-2 lg:grid-cols-4">
        <div
          className="bg-white p-4 rounded-xl shadow-md hover:shadow-lg transition text-center border border-blue-100 cursor-pointer"
          onClick={() => jump.gotoTagList()}
        >
          <p className="text-5xl font-bold text-blue-600 mb-2">{stats.tagCount}</p>
          <p className="text-lg text-gray-700 font-medium">标签总数</p>
        </div>
        <div
          className="bg-white p-4 rounded-xl shadow-md hover:shadow-lg transition text-center border border-green-100 cursor-pointer"
          onClick={() => jump.gotoGroupList()}
        >
          <p className="text-5xl font-bold text-green-600 mb-2">{stats.groupCount}</p>
          <p className="text-lg text-gray-700 font-medium">分组总数</p>
        </div>
        <div
          className="bg-white p-4 rounded-xl shadow-md hover:shadow-lg transition text-center border border-yellow-100 cursor-pointer"
          onClick={() => jump.gotoFavorites()}
        >
          <p className="text-5xl font-bold text-yellow-600 mb-2">
            {stats.favoriteImageCount + stats.favoriteVideoCount}
          </p>
          <p className="text-lg text-gray-700 font-medium">
            收藏夹 ({stats.favoriteImageCount} 图片 / {stats.favoriteVideoCount} 视频)
          </p>
        </div>
        <div
          className="bg-white p-4 rounded-xl shadow-md hover:shadow-lg transition text-center border border-red-100 cursor-pointer"
          onClick={() => jump.gotoTrash()}
        >
          <p className="text-5xl font-bold text-red-600 mb-2">{stats.trashCount}</p>
          <p className="text-lg text-gray-700 font-medium">垃圾箱</p>
        </div>
      </div>

      <div className="gap-4 md:gap-8 grid md:grid-cols-2 lg:grid-cols-4">
        <div className="bg-white p-4 rounded-md md:rounded-xl shadow-md hover:shadow-lg transition border border-gray-100">
          <h4 className="text-xl font-semibold text-gray-700 mb-4">媒体整理情况</h4>
          <ul className="space-y-3 text-gray-600 text-lg">
            <li>
              <span className="font-bold text-indigo-500">{stats.ungroupedMediaCount}</span> 个媒体没有分组
            </li>
            <li>
              <span className="font-bold text-purple-500">{stats.untaggedMediaCount}</span> 个媒体没有标签
            </li>
            <li>
              <span className="font-bold text-red-500">{stats.ungroupedAndUntaggedCount}</span> 个媒体完全孤立
            </li>
          </ul>
        </div>
        <div className="bg-white p-4 rounded-md md:rounded-xl shadow-md hover:shadow-lg transition border border-gray-100">
          <h4 className="text-xl font-semibold text-gray-700 mb-4">近期概览</h4>
          <ul className="space-y-3 text-gray-600 text-lg">
            <li>
              平均图片大小: <span className="font-bold text-green-500">{formatBytes(stats.avgImageSize)}</span>
            </li>
            <li>
              平均视频大小:{" "}
              <span className="font-bold text-green-500">
                {formatBytes(stats.totalVideoSize / Math.max(stats.totalVideoCount, 1))}
              </span>
            </li>
            <li>
              平均视频时长: <span className="font-bold text-yellow-500">{formatDuration(stats.avgVideoDuration)}</span>
            </li>
          </ul>
        </div>
        <div className="bg-white p-4 rounded-md md:rounded-xl shadow-md hover:shadow-lg transition border border-gray-100">
          <h4 className="text-xl font-semibold text-gray-700 mb-4">图片分辨率分布</h4>
          <ul className="space-y-3 text-gray-600 text-lg">
            {combineResolutions(stats.imageResolutionDistribution, []).map((item) => (
              <li key={item.resolution}>
                <span className="font-bold text-gray-700">{item.resolution}</span>: {item.count} 个 ({item.percentage}%)
              </li>
            ))}
          </ul>
        </div>
        <div className="bg-white p-4 rounded-md md:rounded-xl shadow-md hover:shadow-lg transition border border-gray-100">
          <h4 className="text-xl font-semibold text-gray-700 mb-4">视频分辨率分布</h4>
          <ul className="space-y-3 text-gray-600 text-lg">
            {combineResolutions(stats.videoResolutionDistribution, []).map((item) => (
              <li key={item.resolution}>
                <span className="font-bold text-gray-700">{item.resolution}</span>: {item.count} 个 ({item.percentage}%)
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
});
