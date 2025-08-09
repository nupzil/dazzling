import { memo } from "react";
import { create } from "zustand/react";
import { useShallow } from "zustand/shallow";
import { mediaAction } from "@/api/media-action.ts";
import { BaseModal, BaseModalFooter } from "@/features/modals/base/base-modal.tsx";
import { type BaseModalStore, createBaseModalStore, type SuccessCallback } from "@/features/modals/base/base-store.ts";
import { GroupSelector } from "@/features/modals/base/group-selector.tsx";
import type { ModalStatus } from "@/features/modals/base/typed.ts";
import type { EntityRef } from "@/global";
import { useAppStore } from "@/stores/golbal";

interface InternalState extends BaseModalStore {
  mediaIds: string[];
  selected: EntityRef[];
  onSubmit(): Promise<void>;
  onSelectedChange(groups: EntityRef[]): void;
  open: (mediaIds: string[], onSuccess?: SuccessCallback) => Promise<ModalStatus>;
}

// 两个场景复用，列表的批量添加分组，单个媒体的设置分组，两个逻辑是不同的哦，一个新增一个设置
const useModalStore = create<InternalState>((set, get) => {
  return {
    mediaIds: [],
    selected: [],
    ...createBaseModalStore(set),
    open(mediaIds: string[], onSuccess?: SuccessCallback) {
      const { getResolveRef, setResolveRef, setSuccessCallback } = get();
      if (getResolveRef()) return Promise.resolve("exists");
      setSuccessCallback(onSuccess);
      useAppStore.getState().ensureAllGroupsFetched();
      return new Promise((resolve) => {
        setResolveRef(resolve);
        set({ isOpen: true, mediaIds, selected: [] });
      });
    },
    onSelectedChange(selected: EntityRef[]) {
      set({ selected });
    },
    async onSubmit() {
      const { selected, mediaIds, runSubmit } = get();
      await runSubmit(async () => {
        if (selected.length === 0) return;
        await mediaAction.bulkAddGroups(mediaIds, selected);
      });
    },
  };
});

export const useBulkAddMediaToGroupsModalControls = () => {
  return useModalStore(
    useShallow((state) => ({
      openBulkAddMediaToGroupsModal: state.open,
      closeBulkAddMediaToGroupsModal: state.cancel,
    })),
  );
};

export const BulkAddMediaToGroupsModal = memo(() => {
  const { isOpen, selected, isSubmitting, onSubmit, cancel, onSelectedChange } = useModalStore(
    useShallow((state) => ({
      isOpen: state.isOpen,
      cancel: state.cancel,
      selected: state.selected,
      onSubmit: state.onSubmit,
      isSubmitting: state.isSubmitting,
      onSelectedChange: state.onSelectedChange,
    })),
  );

  return (
    <BaseModal open={isOpen} onOpenChange={cancel} title="添加媒体至分组">
      <GroupSelector mode="multiple" value={selected} onChange={onSelectedChange} />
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
