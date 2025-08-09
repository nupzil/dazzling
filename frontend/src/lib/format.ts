export function formatBytes(bytes: number): string {
  if (bytes === 0) return "0 Bytes";
  const k = 1024;
  const sizes = ["Bytes", "KB", "MB", "GB", "TB"];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return `${parseFloat((bytes / k ** i).toFixed(2))} ${sizes[i]}`;
}

export function formatDuration(seconds: number): string {
  const totalSeconds = Math.floor(seconds);
  const h = Math.floor(totalSeconds / 3600);
  const m = Math.floor((totalSeconds % 3600) / 60);
  const s = totalSeconds % 60;

  if (h > 0) {
    return `${h}时${String(m).padStart(2, "0")}分${String(s).padStart(2, "0")}秒`;
  } else if (m > 0) {
    return `${m}分${String(s).padStart(2, "0")}秒`;
  } else {
    return `${String(s).padStart(2, "0")}秒`;
  }
}

export function formatRemainingDeletionTime(deletedAt: Date | string): string {
  const now = new Date();
  const deletedDate = new Date(deletedAt);
  const diffMs = now.getTime() - deletedDate.getTime();
  const passedDays = Math.floor(diffMs / (1000 * 60 * 60 * 24));
  const remaining = Math.max(0, 30 - passedDays);
  return `${remaining} day${remaining !== 1 ? "s" : ""}`;
}
