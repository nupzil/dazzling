import { useEffect } from "react";
import { useAppStore } from "@/stores/golbal";

export function useAllGroups() {
  const allGroups = useAppStore((state) => state.allGroups);
  const ensureAllGroupsFetched = useAppStore((state) => state.ensureAllGroupsFetched);
  useEffect(() => {
    ensureAllGroupsFetched();
  }, []);
  return allGroups;
}
