import { Search } from "lucide-react";
import { useCallback, useMemo, useState } from "react";
import { useShallow } from "zustand/shallow";
import { AsyncButton } from "@/components/async-button";
import { SearchInput } from "@/components/search-input.tsx";
import { Button } from "@/components/ui/button";
import { ConfirmModal } from "@/features/modals/confirm-modal.tsx";
import { EditTagModal, useEditTagModalControls } from "@/features/modals/edit-tag-modal.tsx";
import { MergeTagModal } from "@/features/modals/merge-tag-modal.tsx";
import { cn } from "@/lib/utils.ts";
import { Card } from "@/pages/tags/card";
import { useTagListStore } from "@/pages/tags/store";

export default function TagsPage() {
  const [searchTerm, setSearchTerm] = useState("");
  const { openEditTagModal } = useEditTagModalControls();
  const { items, reload, useBootstrap } = useTagListStore(
    useShallow((state) => ({
      items: state.items,
      reload: state.reload,
      useBootstrap: state.useBootstrap,
    })),
  );

  // 过滤和排序标签
  const filteredTags = useMemo(() => {
    return items
      .filter((tag) => tag.name.toLowerCase().includes(searchTerm.toLowerCase()))
      .sort((a, b) => b.imageCount + b.videoCount - (a.imageCount + a.videoCount));
  }, [items, searchTerm]);

  const onAddTag = useCallback(async () => {
    const resp = await openEditTagModal();
    if (resp === "success") await reload();
  }, []);

  const hotTagIds = useMemo(
    () =>
      items
        .filter((val) => val.imageCount + val.videoCount > 10)
        .sort((a, b) => b.imageCount + b.videoCount - (a.imageCount + a.videoCount))
        .slice(0, 10)
        .map((val) => val.id),
    [items],
  );

  useBootstrap();

  return (
    <div className="py-6">
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center mb-8 gap-4">
        <div>
          <h1 className="text-2xl font-bold mb-2">
            标签管理
            <span className="ml-2 text-muted-foreground text-sm font-normal"> 共 {filteredTags.length} 个标签</span>
          </h1>
          <p className="text-muted-foreground">管理您的媒体标签</p>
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
              placeholder="搜索标签..."
              onSearch={setSearchTerm}
            />
          </div>
          <AsyncButton size="sm" onClick={onAddTag}>
            创建标签
          </AsyncButton>
        </div>
      </div>

      {filteredTags.length === 0 && (
        <div className="text-center py-16">
          <div className="text-muted-foreground mb-4">{searchTerm ? "未找到匹配的标签" : "暂无标签"}</div>
          {searchTerm && (
            <Button variant="outline" onClick={() => setSearchTerm("")}>
              清除搜索
            </Button>
          )}
        </div>
      )}

      <div className="flex flex-wrap gap-2">
        {filteredTags.map((item) => (
          <Card key={item.id} isPopular={hotTagIds.includes(item.id)} item={item} />
        ))}
      </div>

      <EditTagModal />

      <MergeTagModal />

      <ConfirmModal />
    </div>
  );
}
