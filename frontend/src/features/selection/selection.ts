import { create } from "zustand/react";

interface SelectionStore {
  selected: string[];
  isSelectedAll: boolean;

  // 清除全部的选中
  clearSelection(): void;

  // 选中全部
  selectAll(): void;

  // 切换选择：再次点击取消选中
  toggleSelection(mediaId: string): void;

  // 选中一个新的项目，再次点击不取消选中
  selectExclusive(mediaId: string): void;

  // 新增一个选中，再次点击不取消选中
  addSelection(mediaId: string): void;

  // 删除特定的选项（删除操作可能需要这个）
  removeSelection(mediaId: string): void;
}

export const useSelectionStore = create<SelectionStore>((set, get) => {
  return {
    selected: [],
    isSelectedAll: false,
    selectAll() {
      set({ isSelectedAll: true, selected: [] });
    },
    selectExclusive(mediaId: string) {
      set({ selected: [mediaId] });
    },
    addSelection(mediaId: string) {
      const { selected } = get();
      set({ selected: Array.from(new Set([...selected, mediaId])) });
    },
    removeSelection(mediaId: string) {
      const { selected } = get();
      set({ selected: selected.filter((id) => id !== mediaId) });
    },
    clearSelection() {
      set({ selected: [], isSelectedAll: false });
    },
    toggleSelection(mediaId: string) {
      const { selected } = get();
      if (selected.includes(mediaId)) {
        set({ selected: selected.filter((id) => id !== mediaId), isSelectedAll: false });
      } else {
        set({ selected: Array.from(new Set([...selected, mediaId])) });
      }
    },
  };
});
