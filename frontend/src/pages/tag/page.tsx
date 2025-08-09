import { MediaLayoutSwitcher } from "@/features/list/media-layout-switcher.tsx";
import { useMediaListStore } from "@/features/list/store.ts";
import { MoveMediaBetweenTagsModal } from "@/features/modals/move-media-between-tags-modal.tsx";
import { TagDetailCard } from "@/pages/tag/header.tsx";
import { TagMediaListToolbar } from "@/pages/tag/list-toolbar.tsx";
import { useFetchMediaList } from "@/pages/tag/store.ts";

export default function MediaListByTag() {
  const useBootstrap = useMediaListStore((state) => state.useBootstrap);

  useBootstrap(useFetchMediaList(), {});
  return (
    <div className="py-2 md:py-6">
      <TagDetailCard />
      <TagMediaListToolbar />
      <MediaLayoutSwitcher />
      <MoveMediaBetweenTagsModal />
    </div>
  );
}
