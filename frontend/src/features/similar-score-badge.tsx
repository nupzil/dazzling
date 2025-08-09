export const getSimilarityColorClasses = (similarityPercentage: number) => {
  // 高相似度：鲜绿色背景，白色文字
  if (similarityPercentage >= 90) {
    return "bg-emerald-500/80 text-white";
    // 中高相似度：蓝色背景，白色文字
  } else if (similarityPercentage >= 80) {
    return "bg-blue-500/80 text-white";
    // 中等相似度：黄色背景，白色文字
  } else if (similarityPercentage >= 60) {
    return "bg-yellow-500/80 text-white";
  } else {
    return "bg-black/60 text-white ";
  }
};

export function SimilarScoreBadge({ score, className }: { score: number; className?: string }) {
  const cn = [
    "absolute top-1 right-1 text-xs px-2 py-0.5 rounded-full backdrop-blur-sm",
    getSimilarityColorClasses(score * 100),
    className || "",
  ];
  return <span className={cn.join(" ")}>{(score * 100).toFixed(2)}%</span>;
}
