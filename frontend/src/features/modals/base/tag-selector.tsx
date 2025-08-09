import { memo } from "react";
import { Badge } from "@/components/ui/badge";
// import { ScrollArea } from "@/components/ui/scroll-area";
import { MAXIMUM_NUMBER_OF_OPTIONAL_TAGS } from "@/config/constants.ts";
import type { EntityRef } from "@/global.d.ts";
import { useAppStore } from "@/stores/golbal.ts";

interface TagSelectorProps {
  value: EntityRef[];
  filter?: EntityRef[];
  maxSelected?: number;
  searchKeyword?: string;
  mode: "single" | "multiple";
  onChange: (value: EntityRef[]) => void;
}

export const TagSelector = memo(({ mode, maxSelected, value, onChange, searchKeyword, filter }: TagSelectorProps) => {
  const allTags = useAppStore((state) => state.allTags);

  const isDisabled = value.length >= (maxSelected || MAXIMUM_NUMBER_OF_OPTIONAL_TAGS);
  const isSelected = (tag: EntityRef) => value.some((t) => t.id.toString() === tag.id.toString());

  const toggleSelection = (tag: EntityRef) => {
    if (isSelected(tag)) {
      if (mode === "single") {
        onChange([]);
      } else {
        onChange(value.filter((t) => t.id.toString() !== tag.id.toString()));
      }
    } else {
      if (mode === "single") {
        onChange([tag]);
      } else {
        onChange([...value, tag]);
      }
    }
  };

  const filteredTags = allTags
    .filter((tag) => !(filter || []).some((t) => t.id.toString() === tag.id.toString()))
    .filter((tag) => tag.name.toLowerCase().includes((searchKeyword || "").toLowerCase()));

  return (
    // <ScrollArea className="max-h-[220px]">
    <div className="flex flex-wrap gap-2 max-h-[220px] overflow-y-auto ">
      {filteredTags.map((tag) => (
        <Badge
          key={tag.id}
          variant={isSelected(tag) ? undefined : "outline"}
          className={`cursor-pointer px-4 py-1.5 rounded-md ${isDisabled && !isSelected(tag) ? "opacity-50 cursor-not-allowed" : ""}`}
          onClick={() => !(isDisabled && !isSelected(tag)) && toggleSelection(tag)}
        >
          {tag.name}
        </Badge>
      ))}
      {allTags.length === 0 && <p className="leading-[30px] text-sm text-muted-foreground">暂无标签</p>}
    </div>
    // </ScrollArea>
  );
});
