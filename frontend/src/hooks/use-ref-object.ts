import { type RefObject, useRef } from "react";

export function useRefObject<S>(object: S): RefObject<S> {
  const ref = useRef<S>(object);
  ref.current = object;
  return ref;
}
