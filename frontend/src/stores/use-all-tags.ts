import { useEffect } from "react";
import { useAppStore } from "@/stores/golbal";

export function useAllTags() {
  const allTags = useAppStore((state) => state.allTags);
  const ensureAllTagsFetched = useAppStore((state) => state.ensureAllTagsFetched);
  useEffect(() => {
    ensureAllTagsFetched();
  }, []);
  return allTags;
}
