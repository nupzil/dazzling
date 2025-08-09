import { useEffect, useRef } from "react";

export const useInfiniteScroll = (hasMore: boolean, loadMore: () => Promise<void>) => {
  const loadMoreRef = useRef<HTMLDivElement | null>(null);
  const dataRef = useRef({ loading: false, hasMore, loadMore });
  dataRef.current.hasMore = hasMore;
  dataRef.current.loadMore = loadMore;

  useEffect(() => {
    const observer = new IntersectionObserver((entries) => {
      const { loading, hasMore, loadMore } = dataRef.current;
      if (!loading && entries[0].isIntersecting && hasMore) {
        dataRef.current.loading = true;
        loadMore().finally(() => {
          dataRef.current.loading = false;
        });
      }
    });
    const current = loadMoreRef.current;
    if (current) observer.observe(current);
    return () => {
      if (current) observer.unobserve(current);
    };
  }, []);
  return { loadMoreRef };
};
