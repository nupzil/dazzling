import { MediaLayoutSwitcher } from "@/features/list/media-layout-switcher.tsx";
import { useMediaListStore } from "@/features/list/store.ts";
import { RecycleMediaCard } from "@/pages/trash/card.tsx";
import { TrashedMediaListToolbar } from "@/pages/trash/list-toolbar.tsx";
import { fetchTrashedMediaList } from "@/pages/trash/store.ts";
import { useOverridesKeyboardShortcuts } from "@/pages/trash/use-keyboard-overrides.ts";

export default function TrashPage() {
  const useBootstrap = useMediaListStore((state) => state.useBootstrap);

  useOverridesKeyboardShortcuts();
  useBootstrap(fetchTrashedMediaList, {});
  return (
    <div className="space-y-4 py-6">
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
          <h2 className="text-2xl font-bold mb-2">垃圾箱</h2>
          <p className="text-muted-foreground">
            已删除的内容会保留 <span className="font-medium text-primary">30 天</span>，之后将自动清除。
          </p>
        </div>
      </div>
      <TrashedMediaListToolbar />
      <MediaLayoutSwitcher renderItem={RecycleMediaCard} />
    </div>
  );
}
