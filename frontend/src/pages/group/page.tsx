import { MediaLayoutSwitcher } from "@/features/list/media-layout-switcher.tsx";
import { useMediaListStore } from "@/features/list/store.ts";
import { MoveMediaBetweenGroupsModal } from "@/features/modals/move-media-between-groups-modal.tsx";
import { GroupDetailCard } from "@/pages/group/header.tsx";
import { GroupMediaListToolbar } from "@/pages/group/list-toolbar.tsx";
import { useFetchMediaList } from "@/pages/group/store.ts";

export default function GroupDetailPage() {
  const useBootstrap = useMediaListStore((state) => state.useBootstrap);

  useBootstrap(useFetchMediaList(), {});
  return (
    <div className="py-6">
      <GroupDetailCard />
      <GroupMediaListToolbar />
      <MediaLayoutSwitcher />
      <MoveMediaBetweenGroupsModal />
    </div>
  );
}
