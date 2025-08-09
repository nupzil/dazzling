import { useEffect, useRef } from "react";

interface InfiniteLoaderTriggerProps {
  loadMore: () => Promise<void>;
  hasMore: boolean;
  threshold?: string;
  className?: string;
}

export function InfiniteLoaderTrigger(props: InfiniteLoaderTriggerProps) {
  const { className = "", threshold = "200px", ...rest } = props;
  const ref = useRef<HTMLDivElement | null>(null);
  const dataRef = useRef({ loading: false, ...rest });
  dataRef.current = { loading: dataRef.current.loading, ...rest };

  useEffect(() => {
    const observer = new IntersectionObserver(
      (entries) => {
        const { hasMore, loading, loadMore } = dataRef.current;
        if (!hasMore || loading) return;
        if (entries[0].isIntersecting && !loading) {
          dataRef.current.loading = true;
          loadMore().finally(() => {
            dataRef.current.loading = false;
          });
        }
      },
      {
        rootMargin: threshold,
      },
    );

    const el = ref.current;
    if (el) observer.observe(el);

    return () => {
      if (el) observer.unobserve(el);
    };
  }, [threshold, rest.hasMore]);

  return <div ref={ref} className={className} />;
}
