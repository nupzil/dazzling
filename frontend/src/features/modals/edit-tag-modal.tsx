import { memo, useEffect } from "react";
import { useForm } from "react-hook-form";
import { create } from "zustand/react";
import { useShallow } from "zustand/shallow";
import { mediaAction } from "@/api/media-action.ts";
import type { TagStatsResponse } from "@/api/petstore.ts";
import { Form, FormControl, FormField, FormItem, FormLabel, FormMessage } from "@/components/ui/form";
import { Input } from "@/components/ui/input";
import { BaseModal, BaseModalFooter } from "@/features/modals/base/base-modal.tsx";
import { type BaseModalStore, createBaseModalStore, type SuccessCallback } from "@/features/modals/base/base-store.ts";
import type { ModalStatus } from "@/features/modals/base/typed.ts";
import { useAllTags } from "@/stores/use-all-tags";

type FormData = {
  name: string;
};

// 内部状态，外部组件不应该访问这里的属性
interface State extends BaseModalStore {
  mode: "edit" | "create";
  item: TagStatsResponse | null;
  onSubmit(data: FormData): Promise<void>;
  open: (item?: TagStatsResponse, onSuccess?: SuccessCallback) => Promise<ModalStatus>;
}

const TAG_REGEX = /^[\u4e00-\u9fa5a-zA-Z0-9][\u4e00-\u9fa5a-zA-Z0-9_-]{0,11}$/;

const useModalStore = create<State>((set, get) => {
  return {
    item: null,
    mode: "create",
    ...createBaseModalStore(set),
    open(item?: TagStatsResponse, onSuccess?: SuccessCallback) {
      const { getResolveRef, setResolveRef, setSuccessCallback } = get();
      if (getResolveRef()) return Promise.resolve("窗口已经打开了");
      setSuccessCallback(onSuccess);
      return new Promise((resolve) => {
        setResolveRef(resolve);
        set({ isOpen: true, mode: item ? "edit" : "create", item });
      });
    },

    async onSubmit({ name }: FormData) {
      const { item, runSubmit } = get();
      await runSubmit(async () => {
        // 如果没有实际上的变化，就不触发请求了
        if (!item) {
          await mediaAction.createTag(name);
        } else {
          if (name === item.name) return;
          await mediaAction.updateTag(item.id, name);
        }
      });
    },
  };
});

export function useEditTagModalControls() {
  return useModalStore(
    useShallow((state) => ({
      openEditTagModal: state.open,
      closeEditTagModal: state.cancel,
    })),
  );
}

export const EditTagModal = memo(() => {
  const allTag = useAllTags();
  const { isOpen, mode, cancel, originalName, isSubmitting, onSubmit } = useModalStore(
    useShallow((state) => ({
      mode: state.mode,
      isOpen: state.isOpen,
      cancel: state.cancel,
      onSubmit: state.onSubmit,
      isSubmitting: state.isSubmitting,
      originalName: state.item?.name ?? "",
    })),
  );

  const form = useForm({
    defaultValues: {
      name: "",
    },
  });

  function hasExisting(value: string) {
    return allTag.some((val) => val.name === value) && (mode === "edit" ? value !== originalName : true);
  }

  useEffect(() => {
    if (isOpen) {
      form.reset({ name: originalName });
    }
  }, [form.reset, originalName, isOpen]);

  return (
    <BaseModal open={isOpen} onOpenChange={cancel} title={mode === "edit" ? "重命名标签" : "新建标签"}>
      <Form {...form}>
        <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-4 mt-6">
          <FormField
            name="name"
            control={form.control}
            render={({ field }) => (
              <FormItem>
                <FormLabel>标签名称</FormLabel>
                <FormControl>
                  <Input
                    autoFocus
                    type="text"
                    placeholder="请输入标签名"
                    onKeyDown={(ev) => ev.key === "Enter" && form.handleSubmit(onSubmit)()}
                    className="focus-visible:border-primary focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-primary"
                    {...field}
                  />
                </FormControl>
                <FormMessage />
              </FormItem>
            )}
            rules={{
              required: "标签名称是必须的",
              pattern: {
                value: TAG_REGEX,
                message: "只能包含中文、字母、数字、下划线或短横线，且最多12个字符，不能是符号开头",
              },
              validate: (value) => {
                if (hasExisting(value)) {
                  return "标签名已存在";
                }
                return true;
              },
            }}
          />
          <BaseModalFooter onCancel={cancel} isSubmitting={isSubmitting}>
            确定
          </BaseModalFooter>
        </form>
      </Form>
    </BaseModal>
  );
});
