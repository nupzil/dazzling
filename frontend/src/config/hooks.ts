import { useCallback, useMemo } from "react";
import { isMobile } from "@/config/constants.ts";
import { GridPagingMode } from "@/config/enums.ts";
import type { AppConfig } from "@/config/schema.ts";
import { useSetting } from "@/config/store.ts";
import { useRefObject } from "@/hooks/use-ref-object.ts";

// 卡片有内容是自适应高度的，没有预估一个准确的高度，因为整体都是自适应的，只能测量上面固定的卡片的高度，倒是这个 84 是大部分时间上的高度了
export const MAGIC_CARD_HEIGHT_NUMBER = 84;
export const MAGIC_CARD_HEIGHT_CLASSNAME = "h-[84px]";

export function getDefaultPageMode(config: AppConfig) {
  if (isMobile) {
    return GridPagingMode.Virtual;
  }
  if (config.defaultPageMode === "pagination") {
    return GridPagingMode.Paginated;
  } else {
    return GridPagingMode.Virtual;
  }
}

export function useCardImageAspectRatioClassName() {
  const ar = useSetting((config) => config.cardAspectRatio);
  switch (ar) {
    case "3/4":
      return "aspect-[3/4]";
    case "3/3":
      return "aspect-square";
    case "16/9":
      return "aspect-video";
    default:
      return "aspect-[3/4]";
  }
}

export function useEstimateVirtualGridCardItemHeight() {
  const ar = useSetting((config) => config.cardAspectRatio);
  const arRef = useRefObject(ar);

  return useCallback((width: number) => {
    switch (arRef.current) {
      case "3/4":
        return Math.floor((width / 3) * 4 + MAGIC_CARD_HEIGHT_NUMBER);
      case "3/3":
        return Math.floor((width / 3) * 3 + MAGIC_CARD_HEIGHT_NUMBER);
      case "16/9":
        return Math.floor((width / 16) * 9 + MAGIC_CARD_HEIGHT_NUMBER);
      default:
        return Math.floor((width / 3) * 4 + MAGIC_CARD_HEIGHT_NUMBER);
    }
  }, []);
}

export function useGridColumnsClassName() {
  const maxColumns = useSetting((config) => config.columns);
  switch (maxColumns) {
    case "4":
      return "grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-2";
    case "5":
      return "grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-2";
    case "6":
      return "grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-2";
    default:
      return "grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-2";
  }
}

export function useVirtualGridColumns(containerWidth: number): [number, number] {
  const maxColumns = useSetting((config) => Number(config.columns)) as 4 | 5 | 6;

  const currentColumns = useMemo(() => {
    // 根据 Tailwind CSS 的默认断点进行判断
    // sm: 640px, md: 768px, lg: 1024px, xl: 1280px
    if (containerWidth >= 1024) {
      // lg 断点或更大
      return maxColumns;
    } else if (containerWidth >= 768) {
      // md 断点
      // 根据 maxColumns 动态返回
      switch (maxColumns) {
        case 4:
          return 3;
        case 5:
          return 4;
        case 6:
          return 4;
        default:
          return 4;
      }
    } else if (containerWidth >= 640) {
      // sm 断点
      // 根据 maxColumns 动态返回
      switch (maxColumns) {
        case 4:
          return 2;
        case 5:
          return 3;
        case 6:
          return 3;
        default:
          return 3;
      }
    } else {
      // 小于 sm 的断点
      // 根据 maxColumns 动态返回
      switch (maxColumns) {
        case 4:
          return 1;
        case 5:
          return 2;
        case 6:
          return 2;
        default:
          return 2;
      }
    }
  }, [containerWidth, maxColumns]);

  return [currentColumns, 8];
}
