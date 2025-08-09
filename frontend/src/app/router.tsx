import { Route, Routes } from "react-router-dom";
import Dashboard from "@/pages/dashboard/page.tsx";
import FavoritePage from "@/pages/favorites/page.tsx";
import GroupDetailPage from "@/pages/group/page.tsx";
import GroupsPage from "@/pages/groups/page.tsx";
import ImageListPage from "@/pages/images/page.tsx";
import MediaDetailPage from "@/pages/media/page.tsx";
import MediaSimilarityPage from "@/pages/media-similar/page.tsx";
import SettingsPage from "@/pages/settings/page.tsx";
import SimilarClusterPage from "@/pages/similar-cluster/page.tsx";
import SimilarityPage from "@/pages/similar-clusters/page.tsx";
import Statistics from "@/pages/statistics/page.tsx";
import MediaListByTag from "@/pages/tag/page.tsx";
import TagsPage from "@/pages/tags/page.tsx";
import TaskTablePage from "@/pages/tasks/page.tsx";
import TrashPage from "@/pages/trash/page.tsx";
import VideoListPage from "@/pages/videos/page.tsx";

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Dashboard />} />
      <Route path="/images" element={<ImageListPage />} />
      <Route path="/videos" element={<VideoListPage />} />
      <Route path="/images/:mediaId" element={<MediaDetailPage />} />
      <Route path="/videos/:mediaId" element={<MediaDetailPage />} />
      <Route path="/favorites" element={<FavoritePage />} />
      <Route path="/statistics" element={<Statistics />} />
      <Route path="/settings" element={<SettingsPage />} />
      <Route path="/similar" element={<SimilarityPage />} />
      <Route path="/similar/:clusterId" element={<SimilarClusterPage />} />
      <Route path="/images/:mediaId/similar" element={<MediaSimilarityPage />} />
      <Route path="/videos/:mediaId/similar" element={<MediaSimilarityPage />} />
      <Route path="/tasks" element={<TaskTablePage />} />
      <Route path="/trash" element={<TrashPage />} />
      <Route path="/groups" element={<GroupsPage />} />
      <Route path="/groups/:groupId" element={<GroupDetailPage />} />
      <Route path="/tags/" element={<TagsPage />} />
      <Route path="/tags/:tagId" element={<MediaListByTag />} />
    </Routes>
  );
}
