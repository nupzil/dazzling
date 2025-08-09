// 目前支持的所有 action，外部可以使用此修改按键，也可以禁用掉某个按键
export const KeyboardShortcutAction = {
  ModifyMediaTags: "ModifyMediaTags",
  ModifyMediaGroups: "ModifyMediaGroups",
  ModifyFavoriteStatus: "ModifyFavoriteStatus",
  EditMediaDescription: "EditMediaDescription",

  NavigateUp: "NavigateUp",
  NavigateDown: "NavigateDown",
  NavigateLeft: "NavigateLeft",
  NavigateRight: "NavigateRight",

  GoToMediaDetail: "GoToMediaDetail",
  OpenMediaGallery: "OpenMediaGallery",
  GoToSimilarMediaView: "GoToSimilarMediaView",

  TrashMedia: "TrashMedia",
  TogglePaginationMode: "TogglePaginationMode",

  SelectAll: "SelectAll",
  ClearSelection: "ClearSelection",
  SelectFirstVisibleMedia: "SelectFirstVisibleMedia",
} as const;

export type KeyboardShortcutAction = (typeof KeyboardShortcutAction)[keyof typeof KeyboardShortcutAction];
