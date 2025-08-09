import dayjs from "dayjs";
import { useShallow } from "zustand/shallow";
import { TaskStatus } from "@/api/petstore.ts";
import { Empty } from "@/components/empty.tsx";
import { Pagination } from "@/components/pagination.tsx";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { formatDuration } from "@/lib/format.ts";
import { cn } from "@/lib/utils.ts";
import { useTaskStore } from "@/pages/tasks/store.ts";

const options = [
  TaskStatus.pending,
  TaskStatus.processing,
  TaskStatus.completed,
  TaskStatus.failed,
  TaskStatus.cancelled,
];

export default function TaskTable() {
  const { page, total, items, isLoading, pageSize, useBootstrap, status, onStatusFilterChange, loadMore } =
    useTaskStore(
      useShallow((state) => ({
        page: state.page,
        total: state.total,
        items: state.items,
        loadMore: state.loadMore,
        pageSize: state.pageSize,
        isLoading: state.isLoading,
        useBootstrap: state.useBootstrap,
        onStatusFilterChange: state.onStatusFilterChange,
        status: state.status.length > 0 ? state.status[0] : null,
      })),
    );

  useBootstrap();

  return (
    <div className="container mx-auto py-10">
      <div className="flex justify-between mb-8">
        <h1 className="text-4xl font-bold">任务进度</h1>
        <div className="flex items-center gap-2 ">
          <span className="text-sm font-medium">任务状态:</span>
          {options.map((opt) => (
            <button
              key={opt}
              onClick={() => onStatusFilterChange(opt)}
              className={cn(
                "px-3 py-1.5 text-sm rounded-md border transition cursor-pointer",
                status === opt
                  ? "bg-primary text-white border-primary shadow"
                  : "bg-muted text-muted-foreground hover:bg-accent hover:text-accent-foreground border-transparent",
              )}
            >
              {opt}
            </button>
          ))}
        </div>
      </div>
      <Table>
        <TableHeader>
          <TableRow>
            <TableHead>ID</TableHead>
            <TableHead>标题</TableHead>
            <TableHead>状态</TableHead>
            <TableHead>进度</TableHead>
            <TableHead>成功/失败</TableHead>
            <TableHead>消息</TableHead>
            <TableHead>创建时间</TableHead>
            <TableHead>最后更新时间</TableHead>
            <TableHead>持续时间</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {items.map((task) => {
            const progress = task.total > 0 ? ((task.success + task.fail) / task.total) * 100 : 0;
            const statusColor = {
              [TaskStatus.completed]: "bg-green-500",
              [TaskStatus.processing]: "bg-blue-500",
              [TaskStatus.pending]: "bg-yellow-500",
              [TaskStatus.failed]: "bg-red-500",
              [TaskStatus.cancelled]: "bg-gray-500",
            };
            return (
              <TableRow key={task.id}>
                <TableCell>{task.id}</TableCell>
                <TableCell>{task.title}</TableCell>
                <TableCell>
                  <Badge className={`${statusColor[task.status]}`}>{task.status}</Badge>
                </TableCell>
                <TableCell>
                  <div className="flex items-center gap-2 w-[140px]">
                    <Progress value={progress} className="w-[100px]" />
                    <span className="text-sm text-gray-500">{Math.round(progress)}%</span>
                  </div>
                </TableCell>
                <TableCell>
                  {task.success}/{task.fail}/{task.total}
                </TableCell>
                <TableCell className="whitespace-pre-wrap text-sm text-muted-foreground max-w-[320px]">
                  {task.message}
                </TableCell>
                <TableCell>{dayjs(new Date(task.createdAt)).format("YYYY-MM-DD HH:mm:ss")}</TableCell>
                <TableCell>{dayjs(task.updatedAt).format("YYYY-MM-DD HH:mm:ss")}</TableCell>
                <TableCell>
                  {formatDuration((new Date(task.updatedAt).getTime() - new Date(task.createdAt).getTime()) / 1000)}
                </TableCell>
              </TableRow>
            );
          })}
        </TableBody>
      </Table>

      {total === 0 && !isLoading && <Empty />}
      <Pagination page={page} pageSize={pageSize} total={total} onPageChange={loadMore} />
    </div>
  );
}
