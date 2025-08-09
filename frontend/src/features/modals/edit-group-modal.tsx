import { memo, useEffect } from "react";
import { useForm } from "react-hook-form";
import { create } from "zustand/react";
import { useShallow } from "zustand/shallow";
import { mediaAction } from "@/api/media-action.ts";
import type { GroupStatsResponse } from "@/api/petstore.ts";
import { Form, FormControl, FormField, FormItem, FormLabel, FormMessage } from "@/components/ui/form";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { BaseModal, BaseModalFooter } from "@/features/modals/base/base-modal.tsx";
import { type BaseModalStore, createBaseModalStore, type SuccessCallback } from "@/features/modals/base/base-store.ts";
import type { ModalStatus } from "@/features/modals/base/typed.ts";
import { useAllGroups } from "@/stores/use-all-groups";

type FormData = {
  name: string;
  description: string;
};

interface State extends BaseModalStore {
  mode: "edit" | "create";
  item: GroupStatsResponse | null;
  onSubmit(data: FormData): Promise<void>;
  open(item?: GroupStatsResponse, onSuccess?: SuccessCallback): Promise<ModalStatus>;
}

const useModalStore = create<State>((set, get) => {
  return {
    item: null,
    mode: "create",
    ...createBaseModalStore(set),
    open(item?: GroupStatsResponse, onSuccess?: SuccessCallback): Promise<ModalStatus> {
      const { getResolveRef, setResolveRef, setSuccessCallback } = get();
      if (getResolveRef()) return Promise.resolve("exists");
      setSuccessCallback(onSuccess);
      return new Promise((resolve) => {
        setResolveRef(resolve);
        set({ item: item, isOpen: true, mode: item ? "edit" : "create" });
      });
    },
    async onSubmit({ name, description }: FormData) {
      const { mode, item, runSubmit } = get();

      await runSubmit(async () => {
        if (mode === "create") {
          await mediaAction.createGroup(name, description);
        } else {
          if (!item || (name === item.name && description === item.description)) return;
          await mediaAction.updateGroup(item.id, name, description);
        }
      });
    },
  };
});

export function useEditGroupModalControls() {
  return useModalStore(
    useShallow((state) => ({
      openEditGroupModal: state.open,
      closeEditGroupModal: state.cancel,
    })),
  );
}

const Group_REGEX = /^[\u4e00-\u9fa5a-zA-Z0-9][\u4e00-\u9fa5a-zA-Z0-9_-]{0,11}$/;

export const EditGroupModal = memo(() => {
  const allGroups = useAllGroups();
  const { isOpen, mode, cancel, isSubmitting, originalName, originalDescription, onSubmit } = useModalStore(
    useShallow((state) => ({
      mode: state.mode,
      isOpen: state.isOpen,
      cancel: state.cancel,
      onSubmit: state.onSubmit,
      isSubmitting: state.isSubmitting,
      originalName: state.item?.name ?? "",
      originalDescription: state.item?.description ?? "",
    })),
  );

  const form = useForm({
    defaultValues: {
      name: "",
      description: "",
    },
  });

  function hasExisting(value: string) {
    return allGroups.some((val) => val.name === value) && (mode === "edit" ? value !== originalName : true);
  }

  useEffect(() => {
    if (isOpen) {
      form.reset({ name: originalName, description: originalDescription });
    }
  }, [form.reset, originalName, originalDescription, isOpen]);

  return (
    <BaseModal open={isOpen} onOpenChange={cancel} title={mode === "edit" ? "编辑分组" : "创建新分组"}>
      <Form {...form}>
        <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-4 mt-6">
          <FormField
            name="name"
            control={form.control}
            render={({ field }) => (
              <FormItem>
                <FormLabel>分组名称</FormLabel>
                <FormControl>
                  <Input
                    autoFocus
                    placeholder="输入分组名称"
                    className="focus-visible:border-primary focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-primary"
                    {...field}
                  />
                </FormControl>
                <FormMessage />
              </FormItem>
            )}
            rules={{
              required: "分组名称是必须的",
              pattern: {
                value: Group_REGEX,
                message: "只能包含中文、字母、数字、下划线或短横线，且最多12个字符，不能以符号开头",
              },
              validate: (value) => {
                if (hasExisting(value)) {
                  return "分组名已存在";
                }
                return true;
              },
            }}
          />
          <FormField
            name="description"
            control={form.control}
            render={({ field }) => (
              <FormItem>
                <FormLabel>{mode === "create" ? "描述（可选）" : "描述"}</FormLabel>
                <FormControl>
                  <Textarea
                    maxLength={128}
                    placeholder="输入分组描述"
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
            {mode === "create" ? "创建" : "保存"}
          </BaseModalFooter>
        </form>
      </Form>
    </BaseModal>
  );
});
