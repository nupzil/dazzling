import { useEffect, useRef } from "react";

let globalObserver: IntersectionObserver | null = null;
const callbackMap = new WeakMap<Element, () => void>();

function getObserver() {
  if (!globalObserver) {
    globalObserver = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          if (entry.isIntersecting) {
            const callback = callbackMap.get(entry.target);
            if (callback) {
              callback();
              callbackMap.delete(entry.target);
              globalObserver!.unobserve(entry.target);
            }
          }
        }
      },
      {
        rootMargin: "100px",
        threshold: 0.1,
      },
    );
  }
  return globalObserver;
}

export function useDOMVisibility(onVisible: () => void) {
  const hasCalled = useRef(false);
  const ref = useRef<HTMLElement | null>(null);
  const currentObserver = useRef<IntersectionObserver | null>(null);

  useEffect(() => {
    const element = ref.current;
    if (!element || hasCalled.current) return;

    const observer = getObserver();

    callbackMap.set(element, onVisible);
    observer.observe(element);
    currentObserver.current = observer;
    return () => {
      callbackMap.delete(element);
      observer.unobserve(element);
    };
  }, [onVisible]);

  return ref;
}
