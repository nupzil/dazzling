# Command 一览

以下 Command 按照聚合进行划分

## 标签

* 创建 CreateTagCommand
* 更新 UpdateTagCommand
* 删除 DeleteTagsCommand
* 合并 MergeTagsCommand

## 分组

* 创建 CreateGroupCommand
* 更新 UpdateGroupProfileCommand
* 删除 DeleteGroupsCommand
* 排序(全量) ReorderGroupsCommand
* 设置封面 SetGroupCoverMediaCommand
* 分组合并 MergeGroupsCommand
  * 注意分组内的媒体顺序问题
* 向分组内添加 AddMembersToGroupCommand
  * 注意分组内的媒体顺序问题
  * 注意封面
* 删除内部媒体 RemoveMembersFromGroupCommand
  * 注意封面
* 清空分组 ClearGroupMembersCommand
* 移动组内媒体的顺序 MoveGroupMemberCommand
* 组内媒体排序(全量) SortGroupMembersCommand
  * 注意传递的媒体ID需要时全量的

## 媒体

* 更新媒体信息 UpdateMediaBasicInfoCommand
* 添加收藏（批量） FavoriteMediaCommand
* 取消收藏（批量） UnfavoriteMediaCommand
* 移入回收站 ArchiveMediaCommand
* 移出回收站 RestoreMediaCommand
* 还原全部回收站媒体 RestoreAllMediaInTrashCommand
* 回收站内删除 MarkDeletedCommand
* 清空回收站 EmptyTrashCommand
* 设置媒体标签 SetMediaTagsCommand
* 设置媒体分组 SetMediaGroupsCommand
* 添加标签(多对多) AttachTagsToMediaCommand
* 删除标签(多对多) DetachTagsFromMediaCommand
* 添加到分组(多对多) AddMediaToGroupsCommand
* 从分组中删除(多对多) RemoveMediaFromGroupsCommand

## 媒体移动

* 将一批媒体从A标签移动至B标签（B可以是多个吗） MoveMediaBetweenTagsCommand
* 将一批媒体从A分组移动至B分组（B可以是多个吗） MoveMediaBetweenGroupsCommand
