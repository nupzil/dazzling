import clsx from "clsx";
import { Info } from "lucide-react";
import { useState } from "react";
import { LOCAL_STORAGE_IS_HIDE_SYSTEM_TIP_KEY } from "@/config/constants.ts";

const OKValue = "True" as const;

export function SystemTip() {
  const [hideSystemTip, setHideSystemTip] = useState(
    typeof window !== "undefined" && localStorage.getItem(LOCAL_STORAGE_IS_HIDE_SYSTEM_TIP_KEY) === OKValue,
  );
  const [closing, setClosing] = useState(false);

  if (hideSystemTip) return null;

  const handleClose = () => {
    setClosing(true);
    setTimeout(() => {
      localStorage.setItem(LOCAL_STORAGE_IS_HIDE_SYSTEM_TIP_KEY, OKValue);
      setHideSystemTip(true);
    }, 300);
  };

  return (
    <div
      className={clsx(
        "mb-6 p-4 rounded-md border transition-all duration-300 ease-in-out",
        "bg-sky-50 border-sky-200 text-sky-700",
        closing && "opacity-0 translate-y-2",
      )}
    >
      <div className="flex items-start gap-3">
        <Info className="w-5 h-5 mt-1 " />
        <div className="space-y-4 mt-1">
          <div className="space-y-5 text-sm">
            <p className="font-semibold">系统提示：</p>
            <div className="flex items-start gap-3">
              <div className="mt-1 bg-muted p-1 rounded">
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth="2"
                    d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
                  />
                </svg>
              </div>
              <div>
                <p className="font-medium">相似媒体分析任务</p>
                <p>
                  每 3 小时运行一次。新导入的媒体需等待最多 8 小时才参与相似计算。期间可能影响 Python
                  服务性能（单进程，受 Python GIL 限制）。
                </p>
              </div>
            </div>

            <div className="flex items-start gap-3">
              <div className="mt-1 bg-muted p-1 rounded">
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth="2"
                    d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z"
                  />
                </svg>
              </div>
              <div>
                <p className="font-medium">Faiss 向量索引更新</p>
                <p>每 6 小时重建一次。新导入的媒体在索引更新前无法被其他媒体搜索到，但自身可搜索他人。</p>
              </div>
            </div>

            <div className="flex items-start gap-3">
              <div className="mt-1 bg-muted p-1 rounded">
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth="2"
                    d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"
                  />
                </svg>
              </div>
              <div>
                <p className="font-medium">回收站清理时间</p>
                <p>每日北京时间 00:30 开始清理，媒体将从界面隐藏（倒计时归零）。实际删除在 24 小时后执行。</p>
              </div>
            </div>

            <div className="flex items-start gap-3">
              <div className="mt-1 bg-muted p-1 rounded">
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth="2"
                    d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"
                  />
                </svg>
              </div>
              <div>
                <p className="font-medium">媒体导入性能说明</p>
                <p>当前使用多线程导入，受限于 Python GIL，导入期间服务性能下降明显，可能出现卡顿或短暂不可用。</p>
              </div>
            </div>
          </div>

          <button
            onClick={handleClose}
            className="text-xs text-primary cursor-pointer underline mt-2 inline-block hover:opacity-80"
          >
            不再提示
          </button>
        </div>
      </div>
    </div>
  );
}
