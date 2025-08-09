// 不要求顺序，仅仅比较内容是否相同，T 需要支持 === 比较
export function arraysContentEqual<T>(
  source: T[],
  target: T[],
  serializeFn: (item: T) => any = (item) => item,
): boolean {
  if (source.length !== target.length) {
    return false;
  }
  const serializedSource = new Set(source.map(serializeFn));
  for (const item of target) {
    if (!serializedSource.has(serializeFn(item))) {
      return false;
    }
  }
  return true;
}
