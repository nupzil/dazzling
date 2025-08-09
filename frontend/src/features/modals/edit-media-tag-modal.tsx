import { memo, useEffect } from "react";
import { create } from "zustand/react";
import { useShallow } from "zustand/shallow";
import { mediaAction } from "@/api/media-action.ts";
import { Badge } from "@/components/ui/badge";
import { MAXIMUM_NUMBER_OF_OPTIONAL_TAGS } from "@/config/constants.ts";
import { BaseModal, BaseModalFooter } from "@/features/modals/base/base-modal.tsx";
import { type BaseModalStore, createBaseModalStore, type SuccessCallback } from "@/features/modals/base/base-store.ts";
import { TagSelector } from "@/features/modals/base/tag-selector.tsx";
import type { ModalStatus } from "@/features/modals/base/typed.ts";
import type { EntityRef } from "@/global";
import { arraysContentEqual } from "@/lib/eq.ts";
import { useAppStore } from "@/stores/golbal";

interface State extends BaseModalStore {
  mediaId: string;
  selected: EntityRef[];
  original: EntityRef[];

  onSubmit(): Promise<void>;

  onSelectedChange(tags: EntityRef[]): void;
  open: (mediaId: string, mediaTags: EntityRef[], onSuccess?: SuccessCallback) => Promise<ModalStatus>;
}

// 两个场景复用，列表的批量添加，单个媒体的设置，两个逻辑是不同的哦，一个新增一个设置
const useModalStore = create<State>((set, get) => {
  return {
    mediaId: "",
    selected: [],
    original: [],
    ...createBaseModalStore(set),

    open(mediaId: string, mediaTags: EntityRef[], onSuccess?: SuccessCallback) {
      const { getResolveRef, setResolveRef, setSuccessCallback } = get();
      if (getResolveRef()) return Promise.resolve("exists");
      useAppStore.getState().ensureAllTagsFetched();
      setSuccessCallback(onSuccess);
      return new Promise((resolve) => {
        setResolveRef(resolve);
        set({ isOpen: true, selected: mediaTags, mediaId, original: mediaTags });
      });
    },
    onSelectedChange(selected: EntityRef[]) {
      set({ selected });
    },
    async onSubmit() {
      const { original, selected, mediaId, runSubmit } = get();
      await runSubmit(async () => {
        if (arraysContentEqual(original, selected, (a) => a.id)) return;
        return mediaAction.setTags(mediaId as string, selected);
      });
    },
  };
});

export const useEditMediaTagsModalControls = () => {
  return useModalStore(
    useShallow((state) => ({
      openEditMediaTagsModal: state.open,
      closeEditMediaTagsModal: state.cancel,
    })),
  );
};

export const EditMediaTagsModal = memo(() => {
  const { isOpen, original, selected, isSubmitting, onSubmit, cancel, onSelectedChange } = useModalStore(
    useShallow((state) => ({
      isOpen: state.isOpen,
      cancel: state.cancel,
      original: state.original,
      onSubmit: state.onSubmit,
      selected: state.selected,
      isSubmitting: state.isSubmitting,
      onSelectedChange: state.onSelectedChange,
    })),
  );

  const handleTagClick = (tag: EntityRef) => {
    const isSelected = selected.some((t) => t.id === tag.id);
    if (isSelected) {
      onSelectedChange(selected.filter((t) => t.id !== tag.id));
    } else {
      onSelectedChange([...selected, tag]);
    }
  };

  const isDisabled = selected.length >= MAXIMUM_NUMBER_OF_OPTIONAL_TAGS;

  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Enter") {
        onSubmit();
      }
      if (e.key === "Escape") {
        cancel();
      }
      if (e.key === "Backspace") {
        if (selected.length === 0) return;
        onSelectedChange(selected.slice(0, selected.length - 1));
      }
    };
    if (isOpen) {
      window.addEventListener("keydown", onKeyDown);
    } else {
      window.removeEventListener("keydown", onKeyDown);
    }
    return () => {
      window.removeEventListener("keydown", onKeyDown);
    };
  }, [isOpen, onSubmit]);

  return (
    <BaseModal open={isOpen} onOpenChange={cancel} title="编辑媒体的标签">
      <div className="flex flex-col gap-4">
        <h4 className="text-sm font-medium">已选择标签</h4>
        <div className="flex flex-wrap gap-2">
          {selected.map((tag) => (
            <Badge key={tag.id} className="cursor-pointer px-4 py-1.5 rounded-md" onClick={() => handleTagClick(tag)}>
              {tag.name}
            </Badge>
          ))}
          {selected.length === 0 && <p className="leading-[30px] text-sm text-muted-foreground">暂无已选标签</p>}
        </div>
        {isDisabled && <p className="leading-[30px] text-sm text-yellow-600">最多只能选择 10 个标签</p>}

        <h4 className="text-sm font-medium">所有标签</h4>
        <TagSelector
          mode="multiple"
          value={selected}
          onChange={onSelectedChange}
          maxSelected={MAXIMUM_NUMBER_OF_OPTIONAL_TAGS}
        />
      </div>
      <BaseModalFooter
        onCancel={cancel}
        onSubmit={onSubmit}
        isSubmitting={isSubmitting}
        disabled={arraysContentEqual(original, selected, (a) => a.id)}
      >
        确定
      </BaseModalFooter>
    </BaseModal>
  );
});
