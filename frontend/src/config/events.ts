import { EventEmitter } from "eventemitter3";

// 收到事件应该只是标记需要更新，而不是直接 reload，否则可能有太多不必要的更新
// 对接各个 store
export const EventNames = {
  // moveToTrash: "moveToTrash",
  // 收藏状态发生变更（如添加/取消收藏）
  favoriteChanged: "favorite:changed",
  // 垃圾箱状态变更：还原、新增、删除
  trashUpdated: "trash:changed",
  // 标签已被创建/修改/删除（用于触发 UI 重新拉取标签）
  tagsUpdated: "tags:updated",
  // 整个分组结构（名称、顺序）发生变化
  groupsUpdated: "groups:updated",
  // 媒体与分组的绑定关系发生变化（如加入分组、移出分组）
  // groupRelationChanged: "group:relation-changed",
} as const;

// 暂时都不带参数，有需要时再加
export type EventsMap = {
  [EventNames.tagsUpdated]: null;
  [EventNames.trashUpdated]: null;
  [EventNames.groupsUpdated]: null;
  // [EventNames.moveToTrash]: null;
  [EventNames.favoriteChanged]: null;
  // [events.groupRelationChanged]: { groupId: string };
};

// 泛型 Emitter
interface TypedEventEmitter<Events> {
  emit<K extends keyof Events>(event: K, payload: Events[K]): void;
  on<K extends keyof Events>(event: K, fn: (payload: Events[K]) => void): void;
  off<K extends keyof Events>(event: K, fn: (payload: Events[K]) => void): void;
}

export const eventbus = new EventEmitter() as TypedEventEmitter<EventsMap>;
