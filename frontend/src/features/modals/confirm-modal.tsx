import { Loader2Icon } from "lucide-react";
import { memo, useEffect, useRef } from "react";
import { create } from "zustand/react";
import { useShallow } from "zustand/shallow";
import { Button } from "@/components/ui/button";
import { BaseModal } from "@/features/modals/base/base-modal.tsx";
import { type BaseModalStore, createBaseModalStore, type SuccessCallback } from "@/features/modals/base/base-store.ts";
import type { ModalStatus } from "@/features/modals/base/typed.ts";
import { useRefObject } from "@/hooks/use-ref-object.ts";

interface ConfirmModalState extends BaseModalStore {
  title: string;
  okText: string;
  content: string;
  danger: boolean;
  cancelText: string;
  onSubmit(): void;
  open(content: string, options?: Options, onSuccess?: SuccessCallback): Promise<ModalStatus>;
}

interface Options {
  title?: string;
  okText?: string;
  danger?: boolean;
  cancelText?: string;
}

const useModalStore = create<ConfirmModalState>((set, get) => {
  return {
    title: "",
    okText: "",
    content: "",
    danger: false,
    cancelText: "",
    ...createBaseModalStore(set),
    open(content: string, options: Options = {}, onSuccess?: SuccessCallback) {
      const { getResolveRef, setResolveRef, setSuccessCallback } = get();
      if (getResolveRef()) return Promise.resolve("exists");
      setSuccessCallback(onSuccess);
      return new Promise<ModalStatus>((resolve) => {
        setResolveRef(resolve);
        const { title = "确认删除？", okText = "删除", cancelText = "取消", danger = false } = options;
        set({ isOpen: true, content, title, okText, cancelText, danger });
      });
    },
    onSubmit() {
      const { runSubmit, isSubmitting } = get();
      if (isSubmitting) return;
      runSubmit(() => Promise.resolve());
    },
  };
});

export function useConfirmModalControls() {
  return useModalStore(
    useShallow((state) => ({
      openConfirmModal: state.open,
      closeConfirmModal: state.cancel,
    })),
  );
}

export const ConfirmModal = memo(() => {
  const { isOpen, cancel, onSubmit, title, danger, okText, content, cancelText, isSubmitting } = useModalStore(
    useShallow((state) => ({
      onSubmit: state.onSubmit,
      cancel: state.cancel,
      isOpen: state.isOpen,
      title: state.title,
      danger: state.danger,
      okText: state.okText,
      content: state.content,
      cancelText: state.cancelText,
      isSubmitting: state.isSubmitting,
    })),
  );

  const isOpenRef = useRefObject(isOpen);
  const okRef = useRef<HTMLButtonElement>(null);
  const cancelRef = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (!isOpenRef.current) return;
      if (e.key === "ArrowLeft" || e.key === "ArrowRight") {
        const isCancelFocused = document.activeElement === cancelRef.current;
        if (e.key === "ArrowRight" && isCancelFocused) {
          e.preventDefault();
          okRef.current?.focus();
        } else if (e.key === "ArrowLeft" && document.activeElement === okRef.current) {
          e.preventDefault();
          cancelRef.current?.focus();
        }
      }
    };

    document.addEventListener("keydown", handleKeyDown);
    return () => document.removeEventListener("keydown", handleKeyDown);
  }, []);

  return (
    <BaseModal title={title} open={isOpen} onOpenChange={cancel}>
      <div className="py-4">
        <p className="text-sm">{content}</p>
      </div>
      <div className="pt-4 flex justify-end gap-2">
        <Button
          variant="outline"
          ref={cancelRef}
          onClick={cancel}
          className="focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2"
        >
          {cancelText}
        </Button>
        <Button
          ref={okRef}
          onClick={onSubmit}
          variant={danger ? "destructive" : "default"}
          className="focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2"
        >
          {isSubmitting && <Loader2Icon className="animate-spin w-4 h-4" />}
          {okText}
        </Button>
      </div>
    </BaseModal>
  );
});
