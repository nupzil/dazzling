import { CheckIcon, FolderOpenIcon } from "lucide-react";
import { memo } from "react";
import { Command, CommandEmpty, CommandGroup, CommandInput, CommandItem } from "@/components/ui/command";
import { ScrollArea } from "@/components/ui/scroll-area";
import type { EntityRef } from "@/global.d.ts";
import { cn } from "@/lib/utils.ts";
import { useAppStore } from "@/stores/golbal.ts";

interface GroupSelectorProps {
  value: EntityRef[];
  filter?: EntityRef[];
  mode: "single" | "multiple";
  onChange: (value: EntityRef[]) => void;
}

export const GroupSelector = memo(({ mode, value, filter, onChange }: GroupSelectorProps) => {
  const allGroups = useAppStore((state) => state.allGroups);

  const isSelected = (group: EntityRef) => value.some((t) => t.id.toString() === group.id.toString());

  const toggleSelection = (group: EntityRef) => {
    if (isSelected(group)) {
      if (mode === "single") {
        onChange([]);
      } else {
        onChange(value.filter((t) => t.id.toString() !== group.id.toString()));
      }
    } else {
      if (mode === "single") {
        onChange([group]);
      } else {
        onChange([...value, group]);
      }
    }
  };

  const filtered = allGroups.filter((item) => !(filter || []).some((t) => t.id.toString() === item.id.toString()));

  return (
    <div className="flex-1 flex flex-col gap-4 overflow-hidden">
      <Command shouldFilter>
        <CommandInput placeholder="搜索相册..." />
        <CommandEmpty>
          <p className="leading-[30px] text-sm text-muted-foreground">暂无分组</p>
        </CommandEmpty>
        <ScrollArea className="overflow-scroll max-h-80">
          <CommandGroup>
            {filtered.map((album) => (
              <CommandItem
                key={album.id}
                onSelect={() => toggleSelection(album)}
                className={cn(
                  "flex items-center gap-3 py-2 cursor-pointer mb-1",
                  isSelected(album) ? "bg-blue-100" : "",
                )}
              >
                <div className="relative w-12 h-12 flex-shrink-0 overflow-hidden rounded-md border ">
                  {album.coverUrl ? (
                    <img src={album.coverUrl} className="w-full h-full object-cover" alt={album.name} />
                  ) : (
                    <div className="w-full h-full flex items-center justify-center bg-gradient-to-br from-gray-50 to-gray-100">
                      <FolderOpenIcon className="h-12 w-12 text-gray-400" />
                    </div>
                  )}
                </div>
                <div className="flex-1 min-w-0">
                  <div className="text-sm font-medium truncate">{album.name}</div>
                  {album.description && (
                    <div className="text-xs text-muted-foreground truncate">{album.description}</div>
                  )}
                </div>
                <CheckIcon className={cn("h-4 w-4 text-primary", isSelected(album) ? "opacity-100" : "opacity-0")} />
              </CommandItem>
            ))}
          </CommandGroup>
        </ScrollArea>
      </Command>
    </div>
  );
});
