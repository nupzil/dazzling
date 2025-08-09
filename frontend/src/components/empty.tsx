import { FileX2 } from "lucide-react";
import { memo } from "react";

function EmptyState({ text = "暂无数据" }) {
  return (
    <div className="flex flex-col items-center justify-center py-12 text-center text-muted-foreground">
      <FileX2 className="w-10 h-10 mb-4" />
      <p className="text-sm">{text}</p>
    </div>
  );
}
export const Empty = memo(EmptyState);
