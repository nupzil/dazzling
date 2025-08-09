import { KeyboardShortcutAction } from "@/features/shortcuts/keyboard-shortcut-action.ts";

export const DefaultKeyMap = {
  "mod+d": KeyboardShortcutAction.ClearSelection,
  escape: KeyboardShortcutAction.ClearSelection,
  tab: KeyboardShortcutAction.SelectFirstVisibleMedia,

  arrowup: KeyboardShortcutAction.NavigateUp,
  arrowdown: KeyboardShortcutAction.NavigateDown,
  arrowleft: KeyboardShortcutAction.NavigateLeft,
  arrowright: KeyboardShortcutAction.NavigateRight,

  t: KeyboardShortcutAction.ModifyMediaTags,
  g: KeyboardShortcutAction.ModifyMediaGroups,
  e: KeyboardShortcutAction.EditMediaDescription,
  f: KeyboardShortcutAction.ModifyFavoriteStatus,
  s: KeyboardShortcutAction.GoToSimilarMediaView,
  m: KeyboardShortcutAction.TogglePaginationMode,

  delete: KeyboardShortcutAction.TrashMedia,
  enter: KeyboardShortcutAction.GoToMediaDetail,
  space: KeyboardShortcutAction.OpenMediaGallery,
} as Record<string, KeyboardShortcutAction>;
