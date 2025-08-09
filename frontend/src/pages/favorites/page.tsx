import { MediaLayoutSwitcher } from "@/features/list/media-layout-switcher.tsx";
import { useMediaListStore } from "@/features/list/store.ts";
import { FavoriteMediaCard } from "@/pages/favorites/card.tsx";
import { FavoriteMediaListToolbar } from "@/pages/favorites/list-toolbar.tsx";
import { fetchFavoriteList } from "@/pages/favorites/store";
import { useOverridesKeyboardShortcuts } from "@/pages/favorites/use-keyboard-overrides.ts";

export default function FavoritePage() {
  const useBootstrap = useMediaListStore((state) => state.useBootstrap);

  useBootstrap(fetchFavoriteList, {});

  useOverridesKeyboardShortcuts();
  return (
    <div className="space-y-4 py-6">
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
          <h2 className="text-2xl font-bold mb-2">收藏夹</h2>
          <p className="text-muted-foreground">随时回顾你喜爱的精彩片段，一个不落。</p>
        </div>
      </div>
      <FavoriteMediaListToolbar />
      <MediaLayoutSwitcher renderItem={FavoriteMediaCard} />
    </div>
  );
}
