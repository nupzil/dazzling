import { useRef } from "react";

export function useStableObject<T extends object>(initial: T): T {
  const ref = useRef<T>(initial);
  // 把新的值浅合并到旧的 ref.current 上，引用不变
  Object.assign(ref.current, initial);
  return ref.current;
}
