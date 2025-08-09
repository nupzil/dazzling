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
  from: EntityRef | null;
  mediaIds: string[];
  selected: EntityRef[];
  onSubmit(): Promise<void>;
  onSelectedChange(groups: EntityRef[]): void;
  open: (from: EntityRef, mediaIds: string[], onSuccess?: SuccessCallback) => Promise<ModalStatus>;
}

// 两个场景复用，列表的批量添加分组，单个媒体的设置分组，两个逻辑是不同的哦，一个新增一个设置
const useModalStore = create<InternalState>((set, get) => {
  return {
    from: null,
    mediaIds: [],
    selected: [],
    ...createBaseModalStore(set),
    open(from: EntityRef, mediaIds: string[], onSuccess?: SuccessCallback) {
      const { getResolveRef, setResolveRef, setSuccessCallback } = get();
      if (getResolveRef()) return Promise.resolve("exists");
      setSuccessCallback(onSuccess);
      useAppStore.getState().ensureAllGroupsFetched();
      return new Promise((resolve) => {
        setResolveRef(resolve);
        set({ isOpen: true, mediaIds, from, selected: [] });
      });
    },
    onSelectedChange(selected: EntityRef[]) {
      set({ selected });
    },
    async onSubmit() {
      const { from, selected, mediaIds, runSubmit } = get();
      await runSubmit(async () => {
        if (selected.length === 0 || !from) return;
        return mediaAction.bulkMoveMediaBetweenGroups(
          from.id,
          selected.map((val) => val.id),
          mediaIds,
        );
      });
    },
  };
});

export const useMoveMediaBetweenGroupsModalControls = () => {
  return useModalStore(
    useShallow((state) => ({
      openMoveMediaBetweenGroupsModal: state.open,
      closeMoveMediaBetweenGroupsModal: state.cancel,
    })),
  );
};

export const MoveMediaBetweenGroupsModal = memo(() => {
  const { isOpen, from, selected, isSubmitting, onSubmit, cancel, onSelectedChange } = useModalStore(
    useShallow((state) => ({
      from: state.from,
      isOpen: state.isOpen,
      cancel: state.cancel,
      selected: state.selected,
      onSubmit: state.onSubmit,
      isSubmitting: state.isSubmitting,
      onSelectedChange: state.onSelectedChange,
    })),
  );

  return (
    <BaseModal open={isOpen} onOpenChange={cancel} title="移动至">
      <GroupSelector mode="multiple" filter={from ? [from] : []} value={selected} onChange={onSelectedChange} />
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
