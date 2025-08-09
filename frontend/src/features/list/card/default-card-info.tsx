import { memo } from "react";
import { Link } from "react-router-dom";
import type { MediaResponse } from "@/global.d.ts";

export const DefaultMediaCardInfo = memo(({ data }: { data: MediaResponse }) => {
  return (
    <>
      {data.description && (
        <div className="flex items-baseline gap-1">
          <div className="shrink-0">描述:</div>
          <div className="text-muted-foreground/60 text-wrap">{data.description}</div>
        </div>
      )}

      <div className="flex flex-wrap gap-1">
        <div className="py-0.5">标签:</div>
        {data.tags.length === 0 && <span className="py-0.5 italic text-muted-foreground/60">暂无标签</span>}
        {data.tags
          .sort((a, b) => Number(a.id) - Number(b.id))
          .map((item) => (
            <Link
              key={item.id}
              to={`/tags/${item.id}`}
              className="py-0.5 text-xs text-primary cursor-pointer hover:underline"
            >
              #{item.name}
            </Link>
          ))}
      </div>
      <div className="flex flex-wrap gap-1">
        <div className="py-0.5">分组:</div>
        {data.groups.length === 0 && <span className="py-0.5 italic text-muted-foreground/60">暂无分组</span>}
        {data.groups
          .sort((a, b) => Number(a.id) - Number(b.id))
          .map((item) => (
            <Link
              key={item.id}
              to={`/groups/${item.id}`}
              className="hover:text-primary cursor-pointer hover:underline px-2 py-0.5 rounded-full bg-muted"
            >
              {item.name}
            </Link>
          ))}
      </div>
    </>
  );
});
