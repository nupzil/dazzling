import { useEffect, useMemo, useRef, useState } from "react";

import { useEstimateVirtualGridCardItemHeight, useVirtualGridColumns } from "@/config/hooks.ts";

export const useContainerWidth = () => {
  const ref = useRef<HTMLDivElement | null>(null);
  const [containerWidth, setContainerWidth] = useState<number>(0);
  const [columns, columnGutter] = useVirtualGridColumns(containerWidth);
  const estimateVirtualGridCardItemHeight = useEstimateVirtualGridCardItemHeight();

  useEffect(() => {
    if (!ref.current) return;
    const resizeObserver = new ResizeObserver((entries) => {
      if (entries[0]) {
        setContainerWidth(entries[0].contentRect.width);
      }
    });

    resizeObserver.observe(ref.current as HTMLDivElement);

    return () => {
      resizeObserver.disconnect();
    };
  }, []);

  const { itemWidth, itemHeight } = useMemo(() => {
    const width = Math.floor((containerWidth - columnGutter * (columns - 1)) / columns);
    // 这里比较关键，高度需要靠内容撑开，但是初始预估的 height 也要尽量准确一些 下面的 84 是卡片内容的一般情况高度
    // FIXME 目前是可配置的了，这个会更加不准了
    return { itemWidth: width, itemHeight: estimateVirtualGridCardItemHeight(width) };
  }, [containerWidth, columns, columnGutter]);

  return { ref, itemWidth, itemHeight, column: columns, columnGutter };
};
