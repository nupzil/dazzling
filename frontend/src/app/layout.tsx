import { type ReactNode, useEffect } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import Header from "@/app/header.tsx";
import { ScrollToTopButton } from "@/components/scroll-to-top-button.tsx";
import { ThemeProvider } from "@/components/theme-provider.tsx";
import { Toaster } from "@/components/ui/sonner.tsx";
import { LAYOUT_CSS_ID, MODAL_OVERLAY_CSS_SELECTOR, MODAL_ROOT_CSS_SELECTOR } from "@/config/constants.ts";
import { useSelectionStore } from "@/features/selection/selection.ts";

function observeScrollbarChange() {
  if (typeof window === "undefined") return;

  const update = () => {
    const hasScrollbar = window.innerWidth > document.documentElement.clientWidth;
    document.documentElement.classList.toggle("has-scrollbar", hasScrollbar);
  };

  update();

  // 监听窗口大小
  window.addEventListener("resize", update);

  // 监听 DOM 高度变化
  const observer = new MutationObserver(update);
  observer.observe(document.body, {
    attributes: true,
    childList: true,
    subtree: true,
  });

  return () => {
    window.removeEventListener("resize", update);
    observer.disconnect();
  };
}

export default function RootLayout({ children }: Readonly<{ children: ReactNode }>) {
  const location = useLocation();
  const navigate = useNavigate();
  const clearSelection = useSelectionStore((state) => state.clearSelection);

  // 修复 Radix/Dialog 弹窗打开时引起的 UI 弹动
  useEffect(() => {
    const stop = observeScrollbarChange();
    return () => stop?.();
  }, []);

  // 切换页面重置选中状态
  useEffect(() => {
    clearSelection();
  }, [location.pathname]);

  useEffect(() => {
    const onKeydown = (ev: KeyboardEvent) => {
      const isInput = ev.target instanceof HTMLInputElement || ev.target instanceof HTMLTextAreaElement;
      const isContentEditable = (ev.target as HTMLElement).isContentEditable;
      if (isInput || isContentEditable) return;

      const isExistElement = (selector: string) => document.querySelector(selector) != null;
      if (
        isExistElement(MODAL_ROOT_CSS_SELECTOR) ||
        isExistElement(MODAL_OVERLAY_CSS_SELECTOR) ||
        isExistElement(`.lg-container.lg-show.lg-show-in`)
      )
        return;

      if ((ev.metaKey || ev.ctrlKey) && ev.key.toLowerCase() === "arrowup") {
        navigate(-1);
      }
    };
    window.addEventListener("keydown", onKeydown);
    return () => window.removeEventListener("keydown", onKeydown);
  }, []);

  return (
    <ThemeProvider attribute="class" defaultTheme="system" enableSystem disableTransitionOnChange>
      <div
        id={LAYOUT_CSS_ID}
        className="pt-[44px] md:pt-[56px] relative max-w-screen-xl mx-auto w-full px-2 md:px-6 overflow-clip"
      >
        <Header />
        {children}
      </div>
      <Toaster position="top-right" />
      <ScrollToTopButton />
    </ThemeProvider>
  );
}
