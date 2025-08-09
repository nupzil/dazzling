import { useLayoutEffect, useRef } from "react";
import scrollIntoView from "scroll-into-view-if-needed";
import { useShallow } from "zustand/shallow";
import { MEDIA_CARD_CSS_SELECTOR } from "@/config/constants.ts";
import { useMediaActions } from "@/features/actions.ts";
import { useImageGalleryStore } from "@/features/image-gallery.tsx";
import { useSelectionStore } from "@/features/selection/selection.ts";
import { KeyboardShortcutAction } from "@/features/shortcuts/keyboard-shortcut-action.ts";
import type { MediaResponse } from "@/global";
import { useStableObject } from "@/hooks/use-stable-object.ts";

function getFirstVisibleCard() {
  // 获取所有媒体卡片
  const allCards = document.querySelectorAll(MEDIA_CARD_CSS_SELECTOR);
  if (!allCards.length) {
    return null;
  }

  // 遍历并找到第一个完全可见的卡片
  for (const card of allCards) {
    const rect = card.getBoundingClientRect();
    // 检查元素顶部和底部是否都在视口内
    // top >= 0: 顶部在视口上方或边缘
    // top <= window.innerHeight: 顶部在视口下方或边缘
    // 如果需要完全可见，可以添加 rect.bottom <= window.innerHeight 的条件
    if (rect.top >= 0 && rect.top <= window.innerHeight) {
      return card;
    }
  }

  return null;
}

// 默认的 actions 不是保证每个页面都可使用的，一些页面需要覆盖掉。
export function useKeyboardShortcutActions(items: MediaResponse[]): Record<KeyboardShortcutAction, () => void> {
  const actionRef = useMediaActions();
  const openMediaGallery = useImageGalleryStore((state) => state.open);
  const { clearSelection, addSelection, selectExclusive, selected, selectAll } = useSelectionStore(
    useShallow((state) => {
      return {
        selected: state.selected,
        selectAll: state.selectAll,
        addSelection: state.addSelection,
        clearSelection: state.clearSelection,
        selectExclusive: state.selectExclusive,
      };
    }),
  );

  const selectAndScrollToCard = (id: string) => {
    // 切换选中
    selectExclusive(id);
    // 这个库与原生有啥确保，目前感觉差不多
    const el = document.querySelector(`${MEDIA_CARD_CSS_SELECTOR}[data-id="${id}"]`);
    scrollIntoView(el! as HTMLElement, {
      behavior: "smooth", // 平滑滚动
      block: "nearest", // 垂直方向对齐
      inline: "nearest", // 水平方向对齐
      scrollMode: "if-needed", // 只有需要时才滚
    });
  };

  const dataRef = useRef({
    column: 0,
    neighbor: {} as Record<string, Record<"up" | "down" | "left" | "right", string | undefined>>,
  });

  // 计算上下左右的操作映射
  // 这里假设了卡片数据是顺序排列的，从左到右依次
  useLayoutEffect(() => {
    const calcGrid = () => {
      // 这里使用 DOM 的方式计算，后续如果不使用虚拟滚动也能支持
      const cards = document.querySelectorAll<HTMLElement>(MEDIA_CARD_CSS_SELECTOR);
      if (!cards.length) return;
      // column = 同一行内 top 差值 < 5px 的项数
      const firstTop = cards[0].getBoundingClientRect().top;
      let column = 1;
      for (let i = 1; i < cards.length; i++) {
        if (Math.abs(cards[i].getBoundingClientRect().top - firstTop) < 5) column++;
        else break;
      }

      // 计算上下左右的快捷映射
      const map: Record<string, Record<"up" | "down" | "left" | "right", string | undefined>> = {};
      const total = items.length;
      for (let i = 0; i < total; i++) {
        const row = Math.floor(i / column);
        const col = i % column;
        const id = items[i].id;
        if (!id) continue;
        const indexMaps = {
          up: row > 0 ? i - column : undefined,
          down: i + column < total ? i + column : undefined,
          left: col > 0 ? i - 1 : undefined,
          right: col < column - 1 && i + 1 < total ? i + 1 : undefined,
        } as const;

        map[id] = {
          up: undefined,
          down: undefined,
          left: undefined,
          right: undefined,
        };
        for (const key of ["up", "down", "left", "right"] as const) {
          // 有些坑，0 是 false 会忽略第一项，需要判断是否是数字
          const index = indexMaps[key as keyof typeof indexMaps];
          if (typeof index === "number" && items[index]) {
            map[id][key as keyof typeof indexMaps] = items[index].id;
          }
        }
      }
      dataRef.current.neighbor = map;
      dataRef.current.column = column;
    };

    calcGrid();

    const ro = new ResizeObserver(calcGrid);
    const root = document.querySelector(MEDIA_CARD_CSS_SELECTOR)?.parentElement;
    root && ro.observe(root);

    window.addEventListener("resize", calcGrid);
    return () => {
      ro.disconnect();
      window.removeEventListener("resize", calcGrid);
    };
  }, [items]);

  function navigateSelected(dir: "ArrowUp" | "ArrowDown" | "ArrowLeft" | "ArrowRight") {
    if (selected.length !== 1) {
      // TODO 这个或许可以作为配置项
      if (dir === "ArrowDown") {
        const firstCard = getFirstVisibleCard() as HTMLDivElement | null;
        if (firstCard) {
          if (firstCard.dataset.id === items[0].id) {
            addSelection(items[0].id);
          }
        }
      }
      return;
    }

    const dirKey = ({ ArrowUp: "up", ArrowDown: "down", ArrowLeft: "left", ArrowRight: "right" } as const)[dir];

    // 找到下个元素
    const nextId = dataRef.current.neighbor[selected[0]]?.[dirKey];

    if (!nextId) return;

    selectAndScrollToCard(nextId);
  }

  return useStableObject({
    // 全选，页面能否支持全选，应该从 keyMap 覆盖着手
    [KeyboardShortcutAction.SelectAll]: selectAll,
    [KeyboardShortcutAction.ClearSelection]: clearSelection,
    [KeyboardShortcutAction.TogglePaginationMode]: () => {
      clearSelection();
      actionRef.togglePaginationMode();
    },
    [KeyboardShortcutAction.SelectFirstVisibleMedia]() {
      if (selected.length !== 0) return;
      const firstCard = getFirstVisibleCard() as HTMLDivElement | null;
      if (firstCard) {
        selectAndScrollToCard(firstCard.dataset.id as string);
      }
    },
    [KeyboardShortcutAction.NavigateUp]: () => navigateSelected("ArrowUp"),
    [KeyboardShortcutAction.NavigateDown]: () => navigateSelected("ArrowDown"),
    [KeyboardShortcutAction.NavigateLeft]: () => navigateSelected("ArrowLeft"),
    [KeyboardShortcutAction.NavigateRight]: () => navigateSelected("ArrowRight"),
    // 折腾半天上下左右不需要 items 了，下面的操作还是需要
    // 但是也不再处理了，items 从外部传入，可以支持其他数据的上下左右，但是这种场景需要覆盖 刷新的行为
    async [KeyboardShortcutAction.ModifyMediaTags]() {
      if (selected.length === 0) return;
      if (selected.length === 1) {
        const media = items.find((item) => item.id === selected[0]);
        if (media) {
          await actionRef.editMediaTags(media);
        }
        return;
      }
      await actionRef.bulkAddTagsToMedia();
    },
    async [KeyboardShortcutAction.ModifyMediaGroups]() {
      if (selected.length === 0) return;
      if (selected.length === 1) {
        const media = items.find((item) => item.id === selected[0]);
        if (media) {
          await actionRef.editMediaGroups(media);
        }
        return;
      }
      await actionRef.bulkAddGroupsToMedia();
    },
    async [KeyboardShortcutAction.EditMediaDescription]() {
      if (selected.length === 1) {
        const media = items.find((item) => item.id === selected[0]);
        if (media) {
          await actionRef.editMediaDescription(media);
        }
      }
    },
    async [KeyboardShortcutAction.GoToSimilarMediaView]() {
      if (selected.length === 1) {
        const media = items.find((item) => item.id === selected[0]);
        if (media) {
          actionRef.goToSimilarMediaView(media);
        }
      }
    },
    async [KeyboardShortcutAction.GoToMediaDetail]() {
      if (selected.length === 1) {
        const media = items.find((item) => item.id === selected[0]);
        if (media) {
          actionRef.goToMediaDetail(media);
        }
      }
    },
    async [KeyboardShortcutAction.OpenMediaGallery]() {
      if (selected.length === 1) {
        const index = items.findIndex((item) => item.id === selected[0]);
        if (index !== -1) {
          openMediaGallery(items, index);
        }
      }
    },
    async [KeyboardShortcutAction.ModifyFavoriteStatus]() {
      if (selected.length === 0) return;
      if (selected.length === 1) {
        const media = items.find((item) => item.id === selected[0]);
        if (media) {
          await actionRef.toggleFavorite(media);
        }
        return;
      }
      await actionRef.bulkMarkFavorite();
    },
    async [KeyboardShortcutAction.TrashMedia]() {
      if (selected.length === 0) return;
      if (selected.length === 1) {
        const findIndex = items.findIndex((item) => item.id === selected[0]);
        if (findIndex !== -1) {
          // FIXME 这里不好搞啊，方法应该返回状态表示更好，否则没有返回值不知道是取消还是成功，暂时让这个方法返回一个布尔值把
          const isSuccess = await actionRef.moveToTrash(items[findIndex]);
          if (isSuccess) {
            // 键盘操作，如果是单选，应该切换到下一个选中
            const nextIndex = findIndex !== items.length - 1 ? findIndex + 1 : findIndex !== 0 ? findIndex - 1 : null;
            if (nextIndex !== null) {
              addSelection(items[nextIndex].id);
            }
          }
        }
        return;
      }
      await actionRef.moveToTrashSelected();
    },
  }) as Record<KeyboardShortcutAction, () => void>;
}
