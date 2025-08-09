import { type Box, boxesIntersect, useSelectionContainer } from "@air/react-drag-to-select";
import { memo, useEffect, useMemo, useRef } from "react";
import { MEDIA_CARD_CSS_SELECTOR } from "@/config/constants.ts";
import { selectionStatus } from "@/features/selection/context.ts";
import { useSelectionStore } from "@/features/selection/selection.ts";
import type { MediaResponse } from "@/global.d.ts";
import { useRefObject } from "@/hooks/use-ref-object.ts";

// 框选
// 每次框选先清除之前的选中，除非按住 shift 按键
// 框选过程中，每次触发都是先清除，再选中
export const SelectionBox = memo(({ data }: { data: MediaResponse[] }) => {
  const dataRef = useRefObject(data);
  const addSelection = useSelectionStore((state) => state.addSelection);
  const clearSelection = useSelectionStore((state) => state.clearSelection);
  const shiftKey = useRef(false);
  const dragRef = useRef({ items: [] as (Box & { id: string })[] });

  const { DragSelection } = useSelectionContainer(
    useMemo(
      () =>
        ({
          onSelectionStart: () => {
            selectionStatus.isDrag = true;
            if (shiftKey.current === false) {
              clearSelection();
            }
            const divs: HTMLDivElement[] = Array.from(document.querySelectorAll(MEDIA_CARD_CSS_SELECTOR));
            dragRef.current.items = divs.map((val) => {
              const { left, top, width, height } = val.getBoundingClientRect();
              return { left, top, width, height, id: val.dataset.id as string };
            });
          },
          onSelectionEnd: () => {
            // 拖拽事件松开手时需要阻止点击其他位置清除选中的行为。
            dragRef.current.items = [];
            requestAnimationFrame(() => {
              selectionStatus.isDrag = false;
            });
          },
          onSelectionChange: (box: Box) => {
            const scrollAwareBox = {
              ...box,
              top: box.top,
              left: box.left,
            };
            const selectedIds: string[] = [];
            dragRef.current.items.forEach((item) => {
              if (boxesIntersect(scrollAwareBox, item)) {
                selectedIds.push(item.id);
              }
            });
            if (!shiftKey.current) {
              clearSelection();
            }
            dataRef.current
              .filter((val) => selectedIds.includes(val.id))
              .forEach((val) => {
                addSelection(val.id);
              });
          },
          selectionProps: {
            // 注意这个组件需要放在 MEDIA_LIST_CSS_CLASS 元素内部，并且给 MEDIA_LIST_CSS_CLASS 添加相对定位
            style: {
              border: "1px solid #4C85D8",
              background: "rgba(155, 193, 239, 0.4)",
              position: `absolute`,
              zIndex: 1000,
            },
          },
          shouldStartSelecting: (target: HTMLElement) => {
            return (
              !!(target as Element)?.closest(MEDIA_CARD_CSS_SELECTOR) ||
              target?.classList?.contains(MEDIA_CARD_CSS_SELECTOR)
            );
          },
        }) as any,
      [],
    ),
  );

  useEffect(() => {
    const down = (e: KeyboardEvent) => {
      if (e.shiftKey) {
        shiftKey.current = true;
      }
    };
    const up = (e: KeyboardEvent) => {
      if (e.shiftKey) {
        shiftKey.current = false;
      }
    };

    window.addEventListener("keydown", down);
    window.addEventListener("keyup", up);
    return () => {
      window.removeEventListener("keydown", down);
      window.removeEventListener("keyup", up);
    };
  }, []);

  return <DragSelection />;
});
