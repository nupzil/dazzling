import { memo } from "react";
import { create } from "zustand/react";
import { useShallow } from "zustand/shallow";
import { mediaAction } from "@/api/media-action.ts";
import { BaseModal, BaseModalFooter } from "@/features/modals/base/base-modal.tsx";
import { type BaseModalStore, createBaseModalStore, type SuccessCallback } from "@/features/modals/base/base-store.ts";
import { GroupSelector } from "@/features/modals/base/group-selector.tsx";
import type { ModalStatus } from "@/features/modals/base/typed.ts";
import type { EntityRef } from "@/global";
import { arraysContentEqual } from "@/lib/eq.ts";
import { useAppStore } from "@/stores/golbal";

interface State extends BaseModalStore {
  mediaId: string;
  original: EntityRef[];
  selected: EntityRef[];
  onSubmit(): Promise<void>;
  onSelectedChange(groups: EntityRef[]): void;
  open: (mediaId: string, groups: EntityRef[], onSuccess?: SuccessCallback) => Promise<ModalStatus>;
}

// 两个场景复用，列表的批量添加分组，单个媒体的设置分组，两个逻辑是不同的哦，一个新增一个设置
const useModalStore = create<State>((set, get) => {
  return {
    mediaId: "",
    selected: [],
    original: [],
    ...createBaseModalStore(set),
    open(mediaId: string, groups: EntityRef[], onSuccess?: SuccessCallback) {
      const { getResolveRef, setResolveRef, setSuccessCallback } = get();
      if (getResolveRef()) return Promise.resolve("exists");
      // 刷新标签数据
      setSuccessCallback(onSuccess);
      useAppStore.getState().ensureAllGroupsFetched();
      return new Promise((resolve) => {
        setResolveRef(resolve);
        set({ isOpen: true, mediaId, original: groups, selected: groups });
      });
    },
    onSelectedChange(selected: EntityRef[]) {
      set({ selected });
    },
    async onSubmit() {
      const { original, selected, mediaId, runSubmit } = get();
      await runSubmit(async () => {
        if (arraysContentEqual(original, selected, (a) => a.id)) return;
        return mediaAction.setGroups(mediaId as string, selected);
      });
    },
  };
});

export const useEditMediaGroupsModalControls = () => {
  return useModalStore(
    useShallow((state) => ({
      openEditMediaGroupModal: state.open,
      closeEditMediaGroupModal: state.cancel,
    })),
  );
};

export const EditMediaGroupModal = memo(() => {
  const { isOpen, selected, original, isSubmitting, onSubmit, cancel, onSelectedChange } = useModalStore(
    useShallow((state) => ({
      isOpen: state.isOpen,
      cancel: state.cancel,
      original: state.original,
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
        disabled={arraysContentEqual(original, selected, (a) => a.id)}
      >
        保存
      </BaseModalFooter>
    </BaseModal>
  );
});
