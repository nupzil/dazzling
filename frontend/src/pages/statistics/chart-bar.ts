import type { ChartData, ChartOptions } from "chart.js";
import type { DataBucketResponse } from "@/api/petstore.ts";

export const videoSizeChartOptions: ChartOptions<"bar"> = {
  responsive: true,
  indexAxis: "x",
  plugins: {
    legend: { display: false },
    title: { display: false },
  },
  scales: {
    x: {
      grid: { display: false },
      title: {
        display: true,
        text: "文件大小区间",
      },
    },
    y: {
      min: 0.5,
      type: "logarithmic",
      grid: { color: "rgba(200, 200, 200, 0.2)" },
      title: {
        display: true,
        text: "视频数量",
      },
    },
  },
};

export const videoDurationChartOptions: ChartOptions<"bar"> = {
  responsive: true,
  indexAxis: "x",
  plugins: {
    legend: { display: false },
    title: { display: false },
  },
  scales: {
    x: {
      grid: { display: false },
      title: {
        display: true,
        text: "视频时长区间",
      },
    },
    y: {
      min: 0.5,
      type: "logarithmic",
      grid: { color: "rgba(200, 200, 200, 0.2)" },
      title: {
        display: true,
        text: "视频数量",
      },
    },
  },
};

export function toVideoSizeChartData(data: DataBucketResponse[]): ChartData<"bar"> {
  const data1 = data.filter((value) => value.count >= 1);
  return {
    labels: data1.map((d) => d.label),
    datasets: [
      {
        label: "视频数量",
        data: data1.map((d) => d.count),
        backgroundColor: "rgba(255, 95, 132, 0.6)",
        borderColor: "rgba(255, 95, 132, 1)",
        borderWidth: 1,
      },
    ],
  };
}

export function toVideoDurationChartData(data: DataBucketResponse[]): ChartData<"bar"> {
  data = data.filter((value) => value.count >= 1);
  return {
    labels: data.map((d) => d.label),
    datasets: [
      {
        label: "视频数量",
        data: data.map((d) => d.count),
        backgroundColor: "rgba(75, 192, 192, 0.6)",
        borderColor: "rgba(75, 192, 192, 1)",
        borderWidth: 1,
      },
    ],
  };
}

export const tagWordCloudOptions = {
  responsive: true,
  plugins: {
    legend: { display: false },
    tooltip: { enabled: true },
  },
};

export function toTagWordCloudData(data: Array<[string, number]>) {
  return {
    labels: data.map((item) => item[0]),
    datasets: [
      {
        label: "标签使用频率",
        data: data.map(([_, count = 0]) => 10 + count / 10),
        rotate: 0,
        rotationSteps: 1,
        padding: 0,
        color: (ctx: any) => {
          const index = ctx.dataIndex;
          const hue = (index * 47) % 360; // 保证有差异但不突兀
          return `hsl(${hue}, 70%, 60%)`;

          // const v = ctx.parsed?.y;
          // const hue = 220;                       // 固定蓝色系
          // const light = 80 - Math.min(60, v / 5);
          // return `hsl(${hue}, 70%, ${light}%)`;
        },
      },
    ],
  };
}
