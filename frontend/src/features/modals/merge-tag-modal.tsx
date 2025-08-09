import { memo, useEffect, useState } from "react";
import { create } from "zustand/react";
import { useShallow } from "zustand/shallow";
import { mediaAction } from "@/api/media-action.ts";
import { SearchInput } from "@/components/search-input.tsx";
import { MAXIMUM_NUMBER_OF_OPTIONAL_TAGS } from "@/config/constants.ts";
import { BaseModal, BaseModalFooter } from "@/features/modals/base/base-modal.tsx";
import { type BaseModalStore, createBaseModalStore, type SuccessCallback } from "@/features/modals/base/base-store.ts";
import { TagSelector } from "@/features/modals/base/tag-selector.tsx";
import type { ModalStatus } from "@/features/modals/base/typed.ts";
import type { EntityRef } from "@/global";

// 内部状态，外部组件不应该访问这里的属性
interface State extends BaseModalStore {
  sources: EntityRef[];
  onSubmit(targetId: EntityRef): Promise<void>;
  open: (sourceIds: EntityRef[], onSuccess?: SuccessCallback) => Promise<ModalStatus>;
}

const useModalStore = create<State>((set, get) => {
  return {
    sources: [],
    ...createBaseModalStore(set),
    open(sources: EntityRef[], onSuccess?: SuccessCallback) {
      const { getResolveRef, setResolveRef, setSuccessCallback } = get();
      if (getResolveRef()) return Promise.resolve("窗口已经打开了");
      setSuccessCallback(onSuccess);
      return new Promise((resolve) => {
        setResolveRef(resolve);
        set({ isOpen: true, sources });
      });
    },

    async onSubmit(targetId: EntityRef) {
      const { sources, runSubmit } = get();
      await runSubmit(async () => {
        await mediaAction.mergeTag(
          sources.map((val) => val.id),
          targetId.id,
        );
      });
    },
  };
});

export function useMergeTagModalControls() {
  return useModalStore(
    useShallow((state) => ({
      openMergeTagModal: state.open,
      closeMergeTagModal: state.cancel,
    })),
  );
}

export const MergeTagModal = memo(() => {
  // 只是用来控制输入框的状态重置
  const [input, setInput] = useState("");
  const [filter, setFilter] = useState("");
  const [selected, setSelected] = useState<EntityRef[]>([]);
  const { items, isOpen, onSubmit, cancel, isSubmitting } = useModalStore(
    useShallow((state) => ({
      items: state.sources,
      cancel: state.cancel,
      isOpen: state.isOpen,
      onSubmit: state.onSubmit,
      isSubmitting: state.isSubmitting,
    })),
  );

  const handleSubmit = async () => {
    await onSubmit(selected[0]);
  };

  useEffect(() => {
    if (isOpen) {
      setInput("");
      setFilter("");
      setSelected([]);
    }
  }, [isOpen]);

  return (
    <BaseModal open={isOpen} onOpenChange={cancel} title="合并至另一个标签" description="请选择要合并到的目标标签">
      <div className="space-y-2">
        <SearchInput
          placeholder="搜索标签"
          onSearch={setFilter}
          defaultValue={input}
          className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
        />

        <TagSelector
          mode="single"
          filter={items}
          value={selected}
          searchKeyword={filter}
          onChange={setSelected}
          maxSelected={MAXIMUM_NUMBER_OF_OPTIONAL_TAGS}
        />
      </div>

      <BaseModalFooter
        onCancel={cancel}
        onSubmit={handleSubmit}
        isSubmitting={isSubmitting}
        disabled={selected.length === 0}
      >
        确认合并
      </BaseModalFooter>
    </BaseModal>
  );
});
