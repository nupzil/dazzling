import { memo } from "react";
import { Badge } from "@/components/ui/badge.tsx";
import type { EntityRef } from "@/global.d.ts";
import { toggleSelected } from "@/lib/toggle.ts";
import { cn } from "@/lib/utils.ts";

interface BadgeSelectProps {
  label: string;
  value: string[];
  options: EntityRef[];
  onChange: (val: string[]) => void;
}
export const BadgeSelect = memo((props: BadgeSelectProps) => {
  const { onChange, value, options, label } = props;
  return (
    <>
      <div className="text-right text-sm text-muted-foreground block w-full">{label}:</div>
      <div>
        <div className="flex flex-wrap gap-2 ">
          {options.map((tag) => (
            <Badge
              key={tag.id}
              onClick={() => onChange(toggleSelected(tag.id, value))}
              className={cn(
                "cursor-pointer text-sm",
                value.includes(tag.id) ? "bg-blue-600 text-white" : "bg-muted text-muted-foreground",
              )}
            >
              {tag.name}
            </Badge>
          ))}
        </div>
      </div>
    </>
  );
});
