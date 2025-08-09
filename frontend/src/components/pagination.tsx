/** biome-ignore-all lint/suspicious/noArrayIndexKey: 不用 index 用什么？ */
import clsx from "clsx";
import { ChevronLeft, ChevronRight } from "lucide-react";
import { memo } from "react";

type PaginationProps = {
  page: number;
  total: number;
  pageSize: number;
  className?: string;
  siblingCount?: number;
  onPageChange: (page: number) => void;
};

export const Pagination = memo((props: PaginationProps) => {
  const { page, total, pageSize, siblingCount = 3, onPageChange, className } = props;
  const totalPages = Math.ceil(total / pageSize);

  if (totalPages <= 1) return null;

  const DOTS = "...";

  const paginationRange = getPaginationRange({
    totalPages,
    siblingCount,
    currentPage: page,
  });

  return (
    <div className={clsx("flex items-center justify-center gap-2 mt-6", className)}>
      <button
        onClick={() => onPageChange(Math.max(1, page - 1))}
        disabled={page === 1}
        className={clsx(
          "w-8.5 h-8.5 text-sm rounded-md border transition-colors flex items-center justify-center",
          page === 1
            ? "bg-muted text-muted-foreground cursor-not-allowed opacity-50"
            : "bg-background hover:bg-muted cursor-pointer",
        )}
      >
        <ChevronLeft className="w-4 h-4" />
      </button>

      {paginationRange.map((item, idx) =>
        item === DOTS ? (
          <span key={`dots-${idx}`} className="px-2 text-muted-foreground text-sm select-none">
            …
          </span>
        ) : (
          <button
            key={item}
            disabled={item === page}
            onClick={() => onPageChange(item as number)}
            className={clsx(
              "w-8.5 h-8.5 !text-sm rounded-md border transition-colors duration-150",
              item === page
                ? "bg-primary text-primary-foreground border-primary"
                : "bg-background text-foreground border-border hover:bg-muted hover:text-accent-foreground cursor-pointer",
            )}
          >
            {item}
          </button>
        ),
      )}

      <button
        onClick={() => onPageChange(Math.min(totalPages, page + 1))}
        disabled={page === totalPages}
        className={clsx(
          "w-8.5 h-8.5 text-sm rounded-md border transition-colors flex items-center justify-center",
          page === totalPages
            ? "bg-muted text-muted-foreground cursor-not-allowed opacity-50"
            : "bg-background hover:bg-muted cursor-pointer",
        )}
      >
        <ChevronRight className="w-4 h-4" />
      </button>
    </div>
  );
});

function range(start: number, end: number): number[] {
  return Array.from({ length: end - start + 1 }, (_, i) => start + i);
}

function getPaginationRange({
  currentPage,
  totalPages,
  siblingCount,
}: {
  currentPage: number;
  totalPages: number;
  siblingCount: number;
}): (number | string)[] {
  const totalPageNumbers = siblingCount * 2 + 5;

  if (totalPageNumbers >= totalPages) {
    return range(1, totalPages);
  }

  const leftSiblingIndex = Math.max(currentPage - siblingCount, 1);
  const rightSiblingIndex = Math.min(currentPage + siblingCount, totalPages);

  const shouldShowLeftDots = leftSiblingIndex > 2;
  const shouldShowRightDots = rightSiblingIndex < totalPages - 1;

  const DOTS = "...";

  if (!shouldShowLeftDots && shouldShowRightDots) {
    const leftItemCount = 3 + 2 * siblingCount;
    const leftRange = range(1, leftItemCount);
    return [...leftRange, DOTS, totalPages];
  }

  if (shouldShowLeftDots && !shouldShowRightDots) {
    const rightItemCount = 3 + 2 * siblingCount;
    const rightRange = range(totalPages - rightItemCount + 1, totalPages);
    return [1, DOTS, ...rightRange];
  }

  const middleRange = range(leftSiblingIndex, rightSiblingIndex);
  return [1, DOTS, ...middleRange, DOTS, totalPages];
}
