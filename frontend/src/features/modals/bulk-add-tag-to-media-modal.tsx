import { memo, useState } from "react";
import { create } from "zustand/react";
import { useShallow } from "zustand/shallow";
import { mediaAction } from "@/api/media-action.ts";
import { MAXIMUM_NUMBER_OF_OPTIONAL_TAGS } from "@/config/constants.ts";
import { BaseModal, BaseModalFooter } from "@/features/modals/base/base-modal.tsx";
import { type BaseModalStore, createBaseModalStore, type SuccessCallback } from "@/features/modals/base/base-store.ts";
import { InlineAddTagFrom } from "@/features/modals/base/inline-add-tag-from.tsx";
import { TagSelector } from "@/features/modals/base/tag-selector.tsx";
import type { ModalStatus } from "@/features/modals/base/typed.ts";
import type { EntityRef } from "@/global";
import { useAppStore } from "@/stores/golbal";

interface InternalState extends BaseModalStore {
  mediaIds: string[];
  selected: EntityRef[];
  onSubmit(): Promise<void>;
  onSelectedChange(tags: EntityRef[]): void;
  // 先不传递参数
  open: (mediaIds: string[], onSuccess?: SuccessCallback) => Promise<ModalStatus>;
}

// 两个场景复用，列表的批量添加，单个媒体的设置，两个逻辑是不同的哦，一个新增一个设置
const useModalStore = create<InternalState>((set, get) => {
  return {
    mediaIds: [],
    selected: [],
    ...createBaseModalStore(set),
    onSelectedChange(selected: EntityRef[]) {
      set({ selected });
    },
    open(mediaIds: string[], onSuccess?: SuccessCallback) {
      const { getResolveRef, setResolveRef, setSuccessCallback } = get();
      if (getResolveRef()) return Promise.resolve("exists");
      setSuccessCallback(onSuccess);
      useAppStore.getState().ensureAllTagsFetched();
      return new Promise((resolve) => {
        setResolveRef(resolve);
        set({ isOpen: true, selected: [], mediaIds });
      });
    },

    async onSubmit() {
      const { selected, mediaIds, runSubmit } = get();
      await runSubmit(async () => {
        if (selected.length === 0) return;
        await mediaAction.bulkAddTags(mediaIds, selected);
      });
    },
  };
});

export const useBulkAddTagToMediaModalControls = () => {
  return useModalStore(
    useShallow((state) => ({
      openBulkAddTagToMediaModal: state.open,
      closeBulkAddTagToMediaModal: state.cancel,
    })),
  );
};

//  是不是包装成表单比较好，这样可以必填，目前只是相当于取消
export const BulkAddTagToMediaModal = memo(() => {
  const { isOpen, selected, isSubmitting, onSubmit, cancel, onSelectedChange } = useModalStore(
    useShallow((state) => ({
      isOpen: state.isOpen,
      cancel: state.cancel,
      onSubmit: state.onSubmit,
      selected: state.selected,
      isSubmitting: state.isSubmitting,
      onSelectedChange: state.onSelectedChange,
    })),
  );
  const [keyword, setKeyword] = useState("");

  const isDisabled = selected.length >= MAXIMUM_NUMBER_OF_OPTIONAL_TAGS;

  return (
    <BaseModal open={isOpen} onOpenChange={cancel} title="添加标签">
      <div className="flex flex-col gap-4 transition-all duration-200">
        <InlineAddTagFrom placeholder="搜索或创建标签..." needReset={isOpen} onChange={setKeyword} />

        {isDisabled && (
          <p className="leading-[30px] text-sm text-yellow-600">
            最多只能选择 {MAXIMUM_NUMBER_OF_OPTIONAL_TAGS} 个标签
          </p>
        )}
        <TagSelector
          mode="multiple"
          value={selected}
          searchKeyword={keyword}
          onChange={onSelectedChange}
          maxSelected={MAXIMUM_NUMBER_OF_OPTIONAL_TAGS}
        />
      </div>
      <BaseModalFooter
        onCancel={cancel}
        onSubmit={onSubmit}
        isSubmitting={isSubmitting}
        disabled={selected.length === 0}
      >
        添加
      </BaseModalFooter>
    </BaseModal>
  );
});
