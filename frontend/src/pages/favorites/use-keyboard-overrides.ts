import { useMediaListStore } from "@/features/list/store.ts";
import { useSelectionStore } from "@/features/selection/selection.ts";
import { useKeyboardOverrides } from "@/features/shortcuts/use-keyboard-shortcuts.ts";
import { useRefObject } from "@/hooks/use-ref-object.ts";
import { useStableObject } from "@/hooks/use-stable-object.ts";
import { useFavoriteAction } from "@/pages/favorites/action.ts";
export function useOverridesKeyboardShortcuts() {
  const actionRef = useFavoriteAction();
  const selected = useSelectionStore((state) => state.selected);
  const addSelection = useSelectionStore((state) => state.addSelection);
  const items = useMediaListStore((state) => state.items);

  const dataRef = useRefObject({ selected, items });

  useKeyboardOverrides(
    useStableObject({
      f: async () => {
        const { selected, items } = dataRef.current;
        if (selected.length === 0) return;
        if (selected.length === 1) {
          const findIndex = items.findIndex((val) => val.id === selected[0]);
          if (findIndex !== -1) {
            if (await actionRef.unmarkFavorite(items[findIndex])) {
              // 键盘操作，如果是单选，应该切换到下一个选中
              const nextIndex = findIndex !== items.length - 1 ? findIndex + 1 : findIndex !== 0 ? findIndex - 1 : null;
              if (nextIndex !== null) {
                addSelection(items[nextIndex].id);
              }
            }
          }
          return;
        }
        await actionRef.bulkUnmarkFavorite();
      },
    }) as Record<string, () => void>,
  );
}
