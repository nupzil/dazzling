import { AnimatePresence } from "framer-motion";
import { Search } from "lucide-react";
import { useCallback, useMemo, useState } from "react";
import { useShallow } from "zustand/shallow";
import type { GroupStatsResponse } from "@/api/petstore.ts";
import { AsyncButton } from "@/components/async-button";
import { SearchInput } from "@/components/search-input.tsx";
import { SortableGridList } from "@/components/sortable.tsx";
import { Button } from "@/components/ui/button";
import { useGridColumnsClassName } from "@/config/hooks.ts";
import { ConfirmModal } from "@/features/modals/confirm-modal.tsx";
import { EditGroupModal, useEditGroupModalControls } from "@/features/modals/edit-group-modal.tsx";
import { cn } from "@/lib/utils.ts";
import { GroupCard } from "@/pages/groups/card";
import { useGroupListStore } from "@/pages/groups/store";

export default function GroupsPage() {
  const [searchTerm, setSearchTerm] = useState("");
  const { openEditGroupModal } = useEditGroupModalControls();
  const gridClassName = useGridColumnsClassName();

  const { useBootstrap, reload, onDelete, items, onOrderChange } = useGroupListStore(
    useShallow((state) => ({
      items: state.items,
      reload: state.reload,
      onDelete: state.onDelete,
      useBootstrap: state.useBootstrap,
      onOrderChange: state.onOrderChange,
    })),
  );

  // 过滤和排序分组
  const filteredGroups = useMemo(
    () =>
      items.filter(
        (group) =>
          group.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
          group.description?.toLowerCase().includes(searchTerm.toLowerCase()),
      ),
    [items],
  );

  const onAddGroup = useCallback(async () => {
    const resp = await openEditGroupModal();
    if (resp === "success") await reload();
  }, []);

  const onEditGroup = useCallback(async (item: GroupStatsResponse) => {
    const resp = await openEditGroupModal(item);
    if (resp === "success") await reload();
  }, []);

  const renderItem = useCallback((data: GroupStatsResponse) => {
    return <GroupCard data={data} onDelete={onDelete} onEdit={onEditGroup} />;
  }, []);

  useBootstrap();
  return (
    <div className="py-6">
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center mb-8 gap-4">
        <div>
          <h1 className="text-2xl font-bold mb-2">
            分组管理
            <span className="ml-2 text-muted-foreground text-sm font-normal"> 共 {filteredGroups.length} 个分组</span>
          </h1>
          <p className="text-muted-foreground">管理您的媒体分组，支持拖拽排序</p>
        </div>
        <div className="flex gap-3 w-full sm:w-auto">
          <div className="relative flex-1 sm:w-[280px]">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-muted-foreground" />
            <SearchInput
              className={cn(
                "file:text-foreground placeholder:text-muted-foreground selection:bg-primary selection:text-primary-foreground dark:bg-input/30 border-input flex h-9 w-full min-w-0 rounded-md border bg-transparent px-3 py-1 text-base shadow-xs transition-[color,box-shadow] outline-none file:inline-flex file:h-7 file:border-0 file:bg-transparent file:text-sm file:font-medium disabled:pointer-events-none disabled:cursor-not-allowed disabled:opacity-50 md:text-sm",
                "focus-visible:border-ring focus-visible:ring-ring/50 focus-visible:ring-[3px]",
                "aria-invalid:ring-destructive/20 dark:aria-invalid:ring-destructive/40 aria-invalid:border-destructive",
                "pl-10",
              )}
              defaultValue={searchTerm}
              placeholder="搜索分组..."
              onSearch={setSearchTerm}
            />
          </div>
          <AsyncButton size="sm" onClick={onAddGroup}>
            创建分组
          </AsyncButton>
        </div>
      </div>
      {filteredGroups.length === 0 && (
        <div className="text-center py-16">
          <div className="text-muted-foreground mb-4">{searchTerm ? "未找到匹配的分组" : "暂无分组"}</div>
          {searchTerm && (
            <Button variant="outline" onClick={() => setSearchTerm("")}>
              清除搜索
            </Button>
          )}
        </div>
      )}
      <AnimatePresence>
        <SortableGridList
          items={filteredGroups}
          renderItem={renderItem}
          className={gridClassName}
          onOrderChange={onOrderChange}
        />
      </AnimatePresence>
      <EditGroupModal />
      <ConfirmModal />
    </div>
  );
}
