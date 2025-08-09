import { memo, type ReactNode } from "react";
import { Pagination } from "@/components/pagination.tsx";
import { useGridColumnsClassName } from "@/config/hooks.ts";
import type { MediaResponse } from "@/global";
import { cn } from "@/lib/utils";

interface MediaTableProps {
  page: number;
  total: number;
  pageSize: number;
  className?: string;
  items: MediaResponse[];
  onPageChange: (index: number) => void;
  renderItem: (props: { data: MediaResponse; index: number }) => ReactNode;
}

export const MediaGridView = memo((props: MediaTableProps) => {
  const { total, items, pageSize, page, className = "", onPageChange, renderItem } = props;
  const RenderItem = renderItem;
  const gridClassName = useGridColumnsClassName();

  return (
    <div className={cn(className, "select-none")}>
      <div className={gridClassName}>
        {items.map((item, index) => (
          <RenderItem data={item} index={index} key={item.id} />
        ))}
      </div>
      <Pagination page={page} pageSize={pageSize} total={total} onPageChange={onPageChange} />
    </div>
  );
});
