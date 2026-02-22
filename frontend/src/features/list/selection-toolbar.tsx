import { useSelectionStore } from "@/features/selection/selection.ts";

export function SelectionToolbar({ children }: { children: React.ReactNode }) {
  const hasSelection = useSelectionStore((state) => state.selected.length > 0 || state.isSelectedAll);
  if (!hasSelection) return null;
  return <div className="flex items-center gap-2 transition-all duration-200">{children}</div>;
}
