import { useShallow } from "zustand/shallow";
import { useMediaListStore } from "@/features/list/store.ts";
import { useSelectionStore } from "@/features/selection/selection.ts";
import { KeyboardShortcutAction } from "@/features/shortcuts/keyboard-shortcut-action.ts";
import { useKeyboardOverrides } from "@/features/shortcuts/use-keyboard-shortcuts.ts";
import { useRefObject } from "@/hooks/use-ref-object.ts";
import { useStableObject } from "@/hooks/use-stable-object.ts";
import { useTrashAction } from "@/pages/trash/action.ts";

export function useOverridesKeyboardShortcuts() {
  const actionRef = useTrashAction();
  const items = useMediaListStore((state) => state.items);
  const { selected, isSelectedAll, addSelection } = useSelectionStore(
    useShallow((state) => ({
      selected: state.selected,
      isSelectedAll: state.isSelectedAll,
      addSelection: state.addSelection,
    })),
  );

  const dataRef = useRefObject({ items, selected, isSelectedAll });

  useKeyboardOverrides(
    // 必须使用 null 才能覆盖掉
    // 陷阱，使用稳定的引用必须保证内部的方法拿到的对象是正确的
    useStableObject({
      // 回收站不能修改状态
      f: null,
      // 不能跳转到相似媒体
      s: null,
      // 回收站不能修改状态
      t: null,
      // 回收站不能修改状态
      g: null,
      // 回收站不能修改状态
      e: null,
      // 回收站不能进入详情
      enter: null,
      "mod+a": KeyboardShortcutAction.SelectAll,
      delete: async () => {
        const { selected, isSelectedAll } = dataRef.current;
        if (selected.length === 0 && isSelectedAll === false) {
          return;
        }

        let findIndex: number | null = null;
        if (selected.length === 1) {
          findIndex = items.findIndex((val) => val.id === selected[0]);
        }
        const isSuccess = await actionRef.cleanTrash();

        if (findIndex !== null && isSuccess) {
          // 键盘操作，如果是单选，应该切换到下一个选中
          const nextIndex = findIndex !== items.length - 1 ? findIndex + 1 : findIndex !== 0 ? findIndex - 1 : null;
          if (nextIndex !== null) {
            addSelection(items[nextIndex].id);
          }
        }
      },
    }),
  );
}

// as Record<string, KeyboardShortcutAction | null | (() => void)>
