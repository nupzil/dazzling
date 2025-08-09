import { useParams } from "react-router-dom";
import { DefaultMediaListToolbar } from "@/features/list/default-media-list-toolbar.tsx";
import { MediaLayoutSwitcher } from "@/features/list/media-layout-switcher.tsx";
import { useMediaListStore } from "@/features/list/store.ts";
import { useFetchMediaList } from "@/pages/similar-cluster/store.ts";

export default function SimilarClusterPage() {
  const { clusterId } = useParams() as { clusterId: string };

  const useBootstrap = useMediaListStore((state) => state.useBootstrap);

  useBootstrap(useFetchMediaList(), {});

  return (
    <div className="py-2 md:py-6">
      <div className="mb-4 md:mb-6">
        <h1 className="text-2xl font-bold flex items-center">相似集合#{clusterId}</h1>
      </div>

      <DefaultMediaListToolbar />
      <MediaLayoutSwitcher />
    </div>
  );
}
