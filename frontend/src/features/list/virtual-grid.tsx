import { useWindowVirtualizer } from "@tanstack/react-virtual";
import { useContainerWidth } from "@/features/list/use-container-width.ts";
import { useInfiniteScroll } from "@/hooks/use-infinite-scroll.ts";

interface VirtualRowProps<T> {
  items: T[];
  // 可以传递 true 使用 loadMore 控制的
  hasMore?: boolean;
  loadMore: () => Promise<void>;
  renderItem: (props: { data: T; index: number }) => React.ReactNode;
}

export const VirtualGrid = <T,>(props: VirtualRowProps<T>) => {
  const { items, renderItem, loadMore, hasMore = true } = props;

  const { loadMoreRef } = useInfiniteScroll(hasMore, loadMore);
  const { ref: containerRef, itemHeight, column, itemWidth, columnGutter } = useContainerWidth();

  const rowVirtualizer = useWindowVirtualizer({
    overscan: 2,
    count: Math.ceil(items.length / column),
    estimateSize: () => itemHeight + columnGutter,
    measureElement:
      typeof window !== "undefined" ? (element) => element.getBoundingClientRect().height + columnGutter : undefined,
  });

  const RenderItem = renderItem;

  return (
    <div ref={containerRef} className="w-full h-full">
      <div className="w-full relative" style={{ height: `${rowVirtualizer.getTotalSize()}px` }}>
        {rowVirtualizer.getVirtualItems().map((virtualRow) => {
          const rowIndex = virtualRow.index;
          const start = rowIndex * column;
          const end = Math.min(start + column, items.length);
          return (
            <div
              key={virtualRow.key}
              data-index={virtualRow.index}
              ref={rowVirtualizer.measureElement}
              className="absolute top-0 left-0 w-full flex"
              style={{
                gap: columnGutter,
                transform: `translateY(${virtualRow.start}px)`,
              }}
            >
              {items.slice(start, end).map((item, colIndex) => {
                const index = start + colIndex;
                return (
                  <div key={(item as { id: string })?.id ?? index} style={{ width: `${itemWidth}px` }}>
                    <RenderItem data={item} index={index} />
                  </div>
                );
              })}
            </div>
          );
        })}
      </div>
      <div ref={loadMoreRef} className="w-full bg-transparent h-[20px]" />
    </div>
  );
};
