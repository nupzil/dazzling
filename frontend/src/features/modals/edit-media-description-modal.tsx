import { memo, useEffect } from "react";
import { useForm } from "react-hook-form";
import { create } from "zustand/react";
import { useShallow } from "zustand/shallow";
import { mediaAction } from "@/api/media-action.ts";
import { Form, FormControl, FormField, FormItem, FormLabel, FormMessage } from "@/components/ui/form";
import { Textarea } from "@/components/ui/textarea";
import { BaseModal, BaseModalFooter } from "@/features/modals/base/base-modal.tsx";
import { type BaseModalStore, createBaseModalStore, type SuccessCallback } from "@/features/modals/base/base-store.ts";
import type { ModalStatus } from "@/features/modals/base/typed.ts";
import type { MediaResponse } from "@/global";

type FormData = {
  description: string;
};

interface InternalState extends BaseModalStore {
  item: MediaResponse | null;
  onSubmit(data: FormData): Promise<void>;
  open: (item: MediaResponse, onSuccess?: SuccessCallback) => Promise<ModalStatus>;
}

const useModalStore = create<InternalState>((set, get) => {
  return {
    item: null,
    ...createBaseModalStore(set),
    open(item: MediaResponse, onSuccess?: SuccessCallback): Promise<ModalStatus> {
      const { getResolveRef, setResolveRef, setSuccessCallback } = get();
      if (getResolveRef()) return Promise.resolve("exists");
      setSuccessCallback(onSuccess);
      return new Promise((resolve) => {
        setResolveRef(resolve);
        set({ isOpen: true, item: item });
      });
    },
    async onSubmit({ description }: FormData) {
      const { item, runSubmit } = get();
      await runSubmit(() => {
        if (!item || item.description === description) return Promise.resolve();
        return mediaAction.updateMedia(item!.id, description);
      });
    },
  };
});

export function useEditMediaDescriptionModalControls() {
  return useModalStore(
    useShallow((state) => ({
      openEditMediaDescriptionModal: state.open,
      closeEditMediaDescriptionModal: state.cancel,
    })),
  );
}

export const EditMediaDescriptionModal = memo(() => {
  const { isOpen, cancel, isSubmitting, onSubmit, originalDescription } = useModalStore(
    useShallow((state) => ({
      isOpen: state.isOpen,
      cancel: state.cancel,
      onSubmit: state.onSubmit,
      isSubmitting: state.isSubmitting,
      originalDescription: state.item?.description ?? "",
    })),
  );
  const form = useForm({
    defaultValues: {
      description: "",
    },
  });

  useEffect(() => {
    if (isOpen) {
      form.reset({ description: originalDescription });
    }
  }, [form.reset, originalDescription, isOpen]);

  return (
    <BaseModal open={isOpen} onOpenChange={cancel} title="编辑媒体描述">
      <Form {...form}>
        <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-4 mt-6">
          <FormField
            name="description"
            control={form.control}
            render={({ field }) => (
              <FormItem>
                <FormLabel>描述</FormLabel>
                <FormControl>
                  <Textarea
                    maxLength={128}
                    placeholder="输入媒体描述"
                    className="focus-visible:border-primary focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-primary"
                    {...field}
                  />
                </FormControl>
                <FormMessage />
              </FormItem>
            )}
            rules={{
              maxLength: {
                value: 128,
                message: "最多只能输入 128 个字符",
              },
            }}
          />
          <BaseModalFooter onCancel={cancel} isSubmitting={isSubmitting}>
            保存
          </BaseModalFooter>
        </form>
      </Form>
    </BaseModal>
  );
});
