import { toast } from "sonner";

export const customFetcher = async <T>(url: string, options: any = {}): Promise<T> => {
  const res = await fetch(url, options);
  const text = [204, 205, 304].includes(res.status) ? null : await res.text();
  if (!res.ok) {
    // 如果后端有结构化错误返回（如 JSON）可以尝试解析
    let errorBody = null;
    try {
      errorBody = text ? JSON.parse(text) : null;
    } catch {
      errorBody = text;
    }
    throw new Error(errorBody?.message || text || res.statusText);
  }
  return text ? JSON.parse(text) : ({} as T);
};

// 全局错误将其标记为 ignore，外层如果判断存在 ignore=true 则忽略
// 他的功能是比如过：权限过期等错误，直接这里处理，调用方应忽略，因为他们处理不了，也不该处理
export function isNeedHandlerThisError(_error: unknown | Error) {
  // if ((error instanceof Error) ) {
  //   return true
  // }
  return true;
}

export function toastErrorIfNeeded(error: unknown | Error) {
  if (isNeedHandlerThisError(error)) {
    toast.error((error as Error).message || "unknown error", {
      duration: 3500,
    });
  }
}
