import { useEffect } from "react";
import { MODAL_OVERLAY_CSS_SELECTOR, MODAL_ROOT_CSS_SELECTOR } from "@/config/constants.ts";
import { DefaultKeyMap } from "@/features/shortcuts/default-key-map.ts";
import { KeyboardShortcutAction } from "@/features/shortcuts/keyboard-shortcut-action.ts";
import { withShortcutLock } from "@/features/shortcuts/shortcut-lock.ts";
import type { MediaResponse } from "@/global";
import { useStableCallback } from "@/hooks/use-stable-callback.ts";
import { useKeyboardShortcutActions } from "./use-default-action-implement.ts";

// 传递函数，可以增加快捷键，传递null可以禁用掉默认实现，传递 ActionEnum 可以替换快捷键逻辑
type KeyMapValue = KeyboardShortcutAction | (() => Promise<void> | void) | null;

let finalKeyMap: Record<string, KeyMapValue> = {
  ...DefaultKeyMap,
};

// 自动加锁，这样使用方只要是异步函数就行了
export function useKeyboardOverrides(keyMapOverrides?: Record<string, KeyMapValue>) {
  // 好像只能外部保证引用了，内部保证的话会有问题
  useEffect(() => {
    if (keyMapOverrides) {
      finalKeyMap = { ...DefaultKeyMap, ...keyMapOverrides };
    }
    return () => {
      finalKeyMap = { ...DefaultKeyMap };
    };
  }, [keyMapOverrides]);
}

// 通用的键盘处理，有一些前置操作。
// keyMapOverrides?: Record<string, KeyMapValue> 使用全局变量覆盖，不传递参数了。
// FIXME 键盘下键可能无法触发无限加载
export function useKeyboardShortcuts(items: MediaResponse[]) {
  function normalizeKey(ev: KeyboardEvent) {
    const parts: string[] = [];

    const isMac = /macintosh|mac os x/i.test(navigator.userAgent) || /mac/i.test(navigator.platform);

    if (isMac ? ev.metaKey : ev.ctrlKey) {
      parts.push("mod"); // 自动映射
    }

    if (ev.altKey) parts.push("alt");
    if (ev.shiftKey) parts.push("shift");

    const key = ev.key.toLowerCase();

    if (!["control", "shift", "alt", "meta"].includes(key)) {
      if (key === " ") {
        parts.push("space");
      } else {
        parts.push(key);
      }
    }

    return parts.join("+");
  }

  const actions = useKeyboardShortcutActions(items);

  const onKeyDown = useStableCallback((ev: KeyboardEvent) => {
    const isInput = ev.target instanceof HTMLInputElement || ev.target instanceof HTMLTextAreaElement;
    const isContentEditable = (ev.target as HTMLElement).isContentEditable;
    if (isInput || isContentEditable) return;

    const isExistElement = (selector: string) => document.querySelector(selector) != null;
    if (
      isExistElement(MODAL_ROOT_CSS_SELECTOR) ||
      isExistElement(MODAL_OVERLAY_CSS_SELECTOR) ||
      isExistElement(`.lg-container.lg-show.lg-show-in`)
    )
      return;

    const action = finalKeyMap[normalizeKey(ev)];

    // 禁用
    if (action === null) return;

    // 自动加锁，这样使用方只要是异步函数就行了
    withShortcutLock(async () => {
      // 自定义处理器
      if (typeof action === "function") {
        ev.preventDefault();
        return action();
      }
      // 使用默认提供的 action 实现
      if (typeof action === "string" && Object.values(KeyboardShortcutAction).includes(action)) {
        ev.preventDefault();
        return actions[action]?.();
      }
    });
  });

  useEffect(() => {
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, []);
}
