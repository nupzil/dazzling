import { GridIcon } from "@radix-ui/react-icons";
import * as ToggleGroup from "@radix-ui/react-toggle-group";
import { LayoutGridIcon } from "lucide-react";
import { memo } from "react";
import { useShallow } from "zustand/shallow";
import { GridPagingMode } from "@/config/enums.ts";
import { useMediaListStore } from "@/features/list/store.ts";

export const DisplayModeControl = memo(() => {
  const { mode, onDisplayModeChange } = useMediaListStore(
    useShallow((state) => ({
      mode: state.mode,
      onDisplayModeChange: state.onDisplayModeChange,
    })),
  );

  return (
    <ToggleGroup.Root
      type="single"
      value={mode}
      onValueChange={(val) => val && onDisplayModeChange(val as GridPagingMode)}
      className="hidden md:inline-flex items-center gap-1 bg-gray-100 p-1 rounded-lg shadow-sm "
    >
      <ToggleGroup.Item
        value={GridPagingMode.Virtual}
        className="cursor-pointer flex items-center justify-center w-8 h-8 rounded-md text-gray-600 data-[state=on]:bg-white data-[state=on]:text-primary data-[state=on]:shadow-sm transition-all duration-200 hover:bg-gray-200"
      >
        <LayoutGridIcon className="w-4 h-4" />
      </ToggleGroup.Item>
      <ToggleGroup.Item
        value={GridPagingMode.Paginated}
        className="cursor-pointer flex items-center justify-center w-8 h-8 rounded-md text-gray-600 data-[state=on]:bg-white data-[state=on]:text-primary data-[state=on]:shadow-sm transition-all duration-200 hover:bg-gray-200"
      >
        <GridIcon className="w-4 h-4" />
      </ToggleGroup.Item>
    </ToggleGroup.Root>
  );
});
