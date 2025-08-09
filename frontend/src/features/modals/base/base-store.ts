// open 方法需要定制的，可能有不同的参数

import { toastErrorIfNeeded } from "@/api/fetcher.ts";
import type { ModalStatus } from "@/features/modals/base/typed.ts";

export type SuccessCallback = () => Promise<void> | void;

export interface BaseModalStore {
  isOpen: boolean;
  close: () => void;
  cancel: () => void;
  isSubmitting: boolean;
  runSubmit(func: () => Promise<void>): Promise<void>;
  getResolveRef: () => ((result: ModalStatus) => void) | undefined;
  setResolveRef: (func: (result: ModalStatus) => void) => void;
  setSuccessCallback: (callback?: SuccessCallback) => void;
}

type SetFunc = (state: Partial<BaseModalStore>) => void;

// 或许可以考虑支持返回值的。
export const createBaseModalStore = (set: SetFunc) => {
  let resolveRef: ((result: ModalStatus) => void) | undefined;
  let onSuccessCallback: SuccessCallback | undefined;
  return {
    isOpen: false,
    isSubmitting: false,
    getResolveRef() {
      return resolveRef;
    },
    setResolveRef(func: (result: ModalStatus) => void) {
      resolveRef = func;
    },
    setSuccessCallback(callback?: SuccessCallback) {
      onSuccessCallback = callback;
    },
    // 状态在 open 方法中重置，否则关闭时可能能够看到状态变化
    close() {
      if (resolveRef) resolveRef("success");
      resolveRef = undefined;
      set({ isOpen: false, isSubmitting: false });
    },
    cancel() {
      if (resolveRef) resolveRef("cancel");
      resolveRef = undefined;
      set({ isOpen: false, isSubmitting: false });
    },
    runSubmit: async (func: () => Promise<void>) => {
      try {
        set({ isSubmitting: true });
        await func();
        await onSuccessCallback?.();
        if (resolveRef) resolveRef("success");
        resolveRef = undefined;
        set({ isOpen: false, isSubmitting: false });
      } catch (e) {
        toastErrorIfNeeded(e);
        set({ isSubmitting: false });
      }
    },
  };
};
