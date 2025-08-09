import { memo } from "react";
import { create } from "zustand/react";
import { useShallow } from "zustand/shallow";
import { mediaAction } from "@/api/media-action.ts";
import { MAXIMUM_NUMBER_OF_OPTIONAL_TAGS } from "@/config/constants.ts";
import { BaseModal, BaseModalFooter } from "@/features/modals/base/base-modal.tsx";
import { type BaseModalStore, createBaseModalStore, type SuccessCallback } from "@/features/modals/base/base-store.ts";
import { TagSelector } from "@/features/modals/base/tag-selector.tsx";
import type { ModalStatus } from "@/features/modals/base/typed.ts";
import type { EntityRef } from "@/global";
import { useAppStore } from "@/stores/golbal";

interface InternalState extends BaseModalStore {
  from: EntityRef | null;
  mediaIds: string[];
  selected: EntityRef[];
  onSubmit(): Promise<void>;
  onSelectedChange(tags: EntityRef[]): void;
  open: (from: EntityRef, mediaIds: string[], onSuccess?: SuccessCallback) => Promise<ModalStatus>;
}

// 两个场景复用，列表的批量添加，单个媒体的设置，两个逻辑是不同的哦，一个新增一个设置
const useModalStore = create<InternalState>((set, get) => {
  return {
    from: null,
    mediaIds: [],
    selected: [],
    ...createBaseModalStore(set),
    onSelectedChange(selected: EntityRef[]) {
      set({ selected });
    },
    open(from: EntityRef, mediaIds: string[], onSuccess?: SuccessCallback) {
      const { getResolveRef, setResolveRef, setSuccessCallback } = get();
      if (getResolveRef()) return Promise.resolve("exists");
      setSuccessCallback(onSuccess);
      useAppStore.getState().ensureAllTagsFetched();
      return new Promise((resolve) => {
        setResolveRef(resolve);
        set({ isOpen: true, selected: [], mediaIds, from });
      });
    },

    async onSubmit() {
      const { selected, mediaIds, from, runSubmit } = get();
      await runSubmit(async () => {
        if (selected.length === 0 || !from) return;
        return mediaAction.bulkMoveMediaBetweenTags(
          from.id,
          selected.map((val) => val.id),
          mediaIds,
        );
      });
    },
  };
});

export const useMoveMediaBetweenTagsModalControls = () => {
  return useModalStore(
    useShallow((state) => ({
      openMoveMediaBetweenTagsModal: state.open,
      closeMoveMediaBetweenTagsModal: state.cancel,
    })),
  );
};

export const MoveMediaBetweenTagsModal = memo(() => {
  const { from, isOpen, selected, isSubmitting, onSubmit, cancel, onSelectedChange } = useModalStore(
    useShallow((state) => ({
      from: state.from,
      isOpen: state.isOpen,
      cancel: state.cancel,
      onSubmit: state.onSubmit,
      selected: state.selected,
      isSubmitting: state.isSubmitting,
      onSelectedChange: state.onSelectedChange,
    })),
  );

  const isDisabled = selected.length >= MAXIMUM_NUMBER_OF_OPTIONAL_TAGS;

  return (
    <BaseModal open={isOpen} onOpenChange={cancel} title="移动至">
      <div className="flex flex-col gap-4">
        {isDisabled && (
          <p className="leading-[30px] text-sm text-yellow-600">
            最多只能选择 {MAXIMUM_NUMBER_OF_OPTIONAL_TAGS} 个标签
          </p>
        )}
        <TagSelector
          mode="multiple"
          value={selected}
          onChange={onSelectedChange}
          filter={from ? [from] : []}
          maxSelected={MAXIMUM_NUMBER_OF_OPTIONAL_TAGS}
        />
      </div>
      <BaseModalFooter
        onCancel={cancel}
        onSubmit={onSubmit}
        isSubmitting={isSubmitting}
        disabled={selected.length === 0}
      >
        移动
      </BaseModalFooter>
    </BaseModal>
  );
});
