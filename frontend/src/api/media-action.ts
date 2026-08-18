import {
  bulkAddGroups,
  bulkAddTags,
  cleanAllTrashedMedia,
  cleanSelectedTrashedMedia,
  createMediaGroup,
  createMediaTag,
  deleteMediaGroup,
  deleteMediaTag,
  type GroupStatsResponse,
  markMediaAsFavorite,
  markMediaAsTrashed,
  mergeMediaTags,
  moveMediaBetweenGroups,
  moveMediaBetweenTags,
  removeMediaFromGroup,
  removeMediaFromTag,
  renameMediaTag,
  reorderGroupMedia,
  restoreAllTrashedMedia,
  restoreSelectedTrashedMedia,
  setMediaGroups,
  setMediaTags,
  type TagStatsResponse,
  unmarkMediaAsFavorite,
  updateMedia,
  updateMediaGroup,
} from "@/api/petstore.ts";
import { EventNames, eventbus } from "@/config/events.ts";
import type { EntityRef } from "@/global";

// 包装所有的操作，只是为了一层中间处理，如发出事件
class MediaAction {
  async moveToTrash(mediaIds: string[]) {
    await markMediaAsTrashed({ mediaIds: mediaIds });
    eventbus.emit(EventNames.trashUpdated, null);
  }
  async markAsFavorite(mediaIds: string[]) {
    await markMediaAsFavorite({ mediaIds: mediaIds });
    eventbus.emit(EventNames.favoriteChanged, null);
  }
  async unmarkAsFavorite(mediaIds: string[]) {
    await unmarkMediaAsFavorite({ mediaIds: mediaIds });
    eventbus.emit(EventNames.favoriteChanged, null);
  }
  // 两个场景复用，列表的批量添加分组，单个媒体的设置分组，两个逻辑是不同的哦，一个新增一个设置
  async setGroups(mediaId: string, groups: EntityRef[]) {
    await setMediaGroups(mediaId as unknown as number, { groupIds: groups.map((val) => val.id) });
    eventbus.emit(EventNames.groupsUpdated, null);
  }
  async bulkAddGroups(mediaIds: string[], groups: EntityRef[]) {
    await bulkAddGroups({ mediaIds, groupIds: groups.map((val) => val.id) });
    eventbus.emit(EventNames.groupsUpdated, null);
  }
  async bulkMoveMediaBetweenGroups(fromGroupId: string, toGroupIds: string[], mediaIds: string[]) {
    await moveMediaBetweenGroups({
      mediaIds: mediaIds,
      toGroups: toGroupIds,
      fromGroup: fromGroupId,
    });
    eventbus.emit(EventNames.groupsUpdated, null);
  }
  async bulkMoveMediaBetweenTags(fromTagId: string, toTagIds: string[], mediaIds: string[]) {
    await moveMediaBetweenTags({
      toTags: toTagIds,
      fromTag: fromTagId,
      mediaIds: mediaIds,
    });
    eventbus.emit(EventNames.tagsUpdated, null);
  }
  async removeTag(item: TagStatsResponse) {
    await deleteMediaTag(item.id as unknown as number);
    eventbus.emit(EventNames.tagsUpdated, null);
  }
  async removeGroup(item: GroupStatsResponse) {
    await deleteMediaGroup(item.id as unknown as number);
    eventbus.emit(EventNames.groupsUpdated, null);
  }
  async reorderGroup(orderedIds: string[]) {
    await reorderGroupMedia({ orderedIds });
  }
  async reorderGroupMedias(_groupId: string, _orderedIds: string[]) {
    // todo 接口已废弃-后端已修改实现
    // await reorderMediaGroups(groupId as unknown as number, { orderedMediaIds: orderedIds });
  }
  async reorderFavoriteMedias(_orderedIds: string[]) {
    // todo 服务器未实现
  }
  // 两个场景复用，列表的批量添加，单个媒体的设置，两个逻辑是不同的哦，一个新增一个设置
  async setTags(mediaId: string, tags: EntityRef[]) {
    await setMediaTags(mediaId as unknown as number, { tagIds: tags.map((val) => val.id) });
    eventbus.emit(EventNames.tagsUpdated, null);
  }

  async bulkAddTags(mediaIds: string[], tags: EntityRef[]) {
    await bulkAddTags({ mediaIds, tagIds: tags.map((val) => val.id) });
    eventbus.emit(EventNames.tagsUpdated, null);
  }

  async createTag(name: string) {
    await createMediaTag({ tagName: name });
    eventbus.emit(EventNames.tagsUpdated, null);
  }
  async updateTag(tagId: string, name: string) {
    await renameMediaTag(tagId as unknown as number, { tagName: name });
    eventbus.emit(EventNames.tagsUpdated, null);
  }
  async mergeTag(sourceIds: string[], targetId: string) {
    await mergeMediaTags({ sourceTagIds: sourceIds, targetTagId: targetId });
    eventbus.emit(EventNames.tagsUpdated, null);
  }
  async createGroup(name: string, description: string) {
    await createMediaGroup({ name, description });
    eventbus.emit(EventNames.groupsUpdated, null);
  }
  async updateMedia(mediaId: string, description: string) {
    await updateMedia(mediaId as unknown as number, { description });
  }
  async updateGroup(groupId: string, name: string, description: string) {
    await updateMediaGroup(groupId as unknown as number, { name, description });
    eventbus.emit(EventNames.groupsUpdated, null);
  }
  async removeMediaFromGroup(groupId: string, mediaIds: string[]) {
    await removeMediaFromGroup(groupId as unknown as number, { mediaIds });
    eventbus.emit(EventNames.groupsUpdated, null);
  }
  async removeMediaFromTag(tagId: string, mediaIds: string[]) {
    await removeMediaFromTag(tagId as unknown as number, { mediaIds });
    eventbus.emit(EventNames.tagsUpdated, null);
  }
  async removeAllTrashedMedia() {
    await cleanAllTrashedMedia();
    eventbus.emit(EventNames.trashUpdated, null);
  }
  async restoreAllTrashedMedia() {
    await restoreAllTrashedMedia();
    eventbus.emit(EventNames.trashUpdated, null);
  }
  async removeTrashedMedia(mediaIds: string[]) {
    await cleanSelectedTrashedMedia({ mediaIds: mediaIds });
    eventbus.emit(EventNames.trashUpdated, null);
  }
  async restoreTrashedMedia(mediaIds: string[]) {
    await restoreSelectedTrashedMedia({ mediaIds: mediaIds });
    eventbus.emit(EventNames.trashUpdated, null);
  }
}

export const mediaAction = new MediaAction();
