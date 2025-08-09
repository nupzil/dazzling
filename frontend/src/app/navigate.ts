import { useMemo } from "react";
import { useNavigate } from "react-router-dom";
import type { GroupStatsResponse, SimilarMethod } from "@/api/petstore.ts";
import { getConfig } from "@/config/store.ts";
import type { MediaResponse } from "@/global.d.ts";
import { useMediaDetailStore } from "@/pages/media/store.ts";
import { useMediaSimilarListStore } from "@/pages/media-similar/store.ts";

export function useRouterNavigate() {
  const navigate = useNavigate();
  return useMemo(
    () => ({
      goback() {
        navigate(-1);
      },
      gotoImageList() {
        navigate("/images");
      },
      gotoVideoList() {
        navigate("/videos");
      },
      gotoMediaDetail(item: MediaResponse) {
        useMediaDetailStore.getState().preload(item);
        navigate(`/${item.type}s/${item.id}`);
      },
      gotoSimilarMedia(item: MediaResponse, method?: SimilarMethod) {
        const algo = method || getConfig().defaultSimilarityAlgorithm;
        useMediaSimilarListStore.getState().preload(item);
        navigate(`/${item.type}s/${item.id}/similar?method=${algo}`);
      },
      gotoGroupList() {
        navigate("/groups");
      },
      gotoGroupMedias(item: GroupStatsResponse) {
        navigate(`/groups/${item.id}`);
      },
      gotoTagList() {
        navigate("/tags");
      },
      gotoFavorites() {
        navigate("/favorites");
      },
      gotoTrash() {
        navigate("/trash");
      },
    }),
    [],
  );
}
