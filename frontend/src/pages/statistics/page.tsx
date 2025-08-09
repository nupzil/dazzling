"use client";
import {
  ArcElement,
  BarElement,
  CategoryScale,
  Chart as ChartJS,
  Legend,
  LinearScale,
  LogarithmicScale,
  Title,
  Tooltip,
} from "chart.js";
import { WordCloudController, WordElement } from "chartjs-chart-wordcloud";
import { memo } from "react";
import { Bar, Chart } from "react-chartjs-2";
import { useDashboardStore } from "@/pages/dashboard/store";
import {
  tagWordCloudOptions,
  toTagWordCloudData,
  toVideoDurationChartData,
  toVideoSizeChartData,
  videoDurationChartOptions,
  videoSizeChartOptions,
} from "./chart-bar";

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
  ArcElement,
  WordElement,
  WordCloudController,
  LogarithmicScale,
);

function normalizeFrameRate(fps: string) {
  if (Math.abs(Number(fps) - 29.97) < 1) return 30;
  if (Math.abs(Number(fps) - 59.94) < 1) return 60;
  if (Math.abs(Number(fps) - 23.98) < 1) return 24;
  return Number(fps);
}

export default function Statistics() {
  const stats = useDashboardStore((state) => state.stats);
  const useBootstrap = useDashboardStore((state) => state.useBootstrap);

  const videoSizeChartData = toVideoSizeChartData(stats.videoSizeDistribution);
  const videoDurationChartData = toVideoDurationChartData(stats.videoDurationDistribution);
  const tagWordCloudData = toTagWordCloudData(stats.tagUsageDistribution);

  useBootstrap();

  const mergedFpsDist: Record<number, number> = {};

  for (const [rawFps, cnt] of stats.videoFpsDistribution) {
    const fps = normalizeFrameRate(rawFps);
    mergedFpsDist[fps] = (mergedFpsDist[fps] ?? 0) + cnt;
  }

  const fps = Object.entries(mergedFpsDist)
    .map(([fps, cnt]) => [Number(fps), cnt] as [number, number])
    .sort((a, b) => a[0] - b[0]);

  return (
    <div className="py-4 md:py-10">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 md:gap-8 mb-6 md:mb-14">
        <div className="bg-white p-6 rounded-xl shadow-md border border-gray-100 flex flex-col justify-between">
          <h4 className="text-xl font-semibold text-gray-700 mb-4 text-center">视频文件大小分布</h4>
          <div className="h-64 flex items-center justify-center">
            <Bar data={videoSizeChartData as any} options={videoSizeChartOptions} />
          </div>
        </div>
        {stats.tagUsageDistribution.length > 0 && (
          <div className="bg-white p-6 rounded-xl shadow-md border border-gray-100">
            <h4 className="text-xl font-semibold text-gray-700 mb-4 text-center">标签使用频率</h4>
            <div className="h-64 flex items-center justify-center">
              <Chart
                data={tagWordCloudData as any}
                type={WordCloudController.id as any}
                options={tagWordCloudOptions as any}
              />
            </div>
          </div>
        )}
        <div className="bg-white p-6 rounded-xl shadow-md border border-gray-100 flex flex-col justify-between">
          <h4 className="text-xl font-semibold text-gray-700 mb-4 text-center">视频时长分布</h4>
          <div className="h-64 flex items-center justify-center">
            <Bar data={videoDurationChartData as any} options={videoDurationChartOptions} />
          </div>
        </div>
      </div>
      <div className="bg-white p-6 rounded-xl shadow-md border border-gray-100">
        <h4 className="text-xl font-semibold text-gray-700 mb-4">高级媒体属性</h4>
        <div className="text-gray-600 text-base grid grid-cols-1 md:grid-cols-4 gap-4">
          <div>
            <p className="font-semibold text-indigo-600 mb-1">图片格式分布:</p>
            <ULList data={stats.imageFormatDistribution} unit="张" />
          </div>
          <div>
            <p className="font-semibold text-purple-600 mb-1">视频格式分布:</p>
            <ULList data={stats.videoFormatDistribution} unit="个" />
          </div>
          <div>
            <p className="font-semibold text-green-600 mb-1">视频编码分布:</p>
            <ULList data={stats.videoCodecDistribution} unit="个" />
          </div>
          <div>
            <p className="font-semibold text-red-600 mb-1">视频帧率分布:</p>
            <ULList data={fps as any} unit="个" />
          </div>
        </div>
      </div>
    </div>
  );
}

const ULList = memo(({ data, unit }: { data: [string, number][]; unit: string }) => {
  const total = data.reduce((total, curr) => total + curr[1], 0);

  return (
    <ul className="list-none space-y-1">
      {data
        .sort((a, b) => b[1] - a[1])
        .map((item) => {
          const percentage = ((item[1] / total) * 100).toFixed(2);
          return (
            <li
              key={item[0]}
              className="flex justify-between items-center p-1 rounded hover:bg-gray-100 transition-colors"
            >
              <span className="font-medium text-gray-800">{item[0]}</span>
              <div className="flex items-baseline gap-2">
                <span className="font-bold text-gray-900">
                  {item[1]} {unit}
                </span>
                <span className="text-sm text-blue-600 font-normal">{percentage}%</span>
              </div>
            </li>
          );
        })}
    </ul>
  );
});
