import { useParams } from "react-router-dom";
import { ImageGallery } from "@/features/image-gallery.tsx";
import { ActionBar } from "@/pages/media/action-bar.tsx";
import { MediaGroupEditor } from "@/pages/media/media-group-editor.tsx";
import { MediaMetadataSection } from "@/pages/media/media-metadata-section.tsx";
import { MediaTagsEditor } from "@/pages/media/media-tags-editor.tsx";
import { Player } from "@/pages/media/player";
import { SimilarMediaList } from "@/pages/media/similar-media-list.tsx";
import { useMediaDetailStore } from "@/pages/media/store";

export default function MediaDetailPage() {
  const { mediaId } = useParams() as { mediaId: string };
  const useBootstrap = useMediaDetailStore((state) => state.useBootstrap);

  useBootstrap(mediaId);
  return (
    <div className="grid grid-cols-1 md:grid-cols-6 gap-8 mt-6 pt-4 pb-4 md:pb-10">
      <div className="md:col-span-4 flex flex-col gap-6">
        <Player />
        <ActionBar />
        <MediaMetadataSection />
        <MediaTagsEditor />
        <MediaGroupEditor />
      </div>
      <div className="md:col-span-2">
        <SimilarMediaList />
      </div>
      <ImageGallery />
    </div>
  );
}
