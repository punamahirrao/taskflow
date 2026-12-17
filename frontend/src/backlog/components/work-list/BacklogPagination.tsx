import { ChevronFirst, ChevronLast, ChevronLeft, ChevronRight } from "lucide-react";
import { useTranslation } from "../../../common/shared/i18n/hooks/useTranslation";
import type { BacklogPaginationProps } from "../../entities/backlogPagination";

export function BacklogPagination({
  page,
  pageCount,
  from,
  to,
  total,
  disabled,
  onPageChange,
}: BacklogPaginationProps) {
  const { t } = useTranslation();
  const buttonClass =
    "grid size-9 place-items-center rounded-lg border border-line bg-surface text-content hover:bg-subtle focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent disabled:cursor-not-allowed disabled:opacity-40";
  return (
    <nav
      aria-label={t("backlog.pagination")}
      className="flex flex-wrap items-center justify-between gap-3 border-t border-line px-4 py-3 md:px-5"
    >
      <p className="text-xs text-muted" role="status" aria-live="polite" aria-atomic="true">
        {t("backlog.recordRange", { from, to, total })}
      </p>
      <div className="grid grid-cols-2 items-center gap-2 sm:flex">
        <button
          type="button"
          className={`${buttonClass} hidden sm:grid`}
          aria-label={t("backlog.firstPage")}
          disabled={disabled || page === 1}
          onClick={() => onPageChange(1)}
        >
          <ChevronFirst size={17} aria-hidden="true" />
        </button>
        <button
          type="button"
          className={buttonClass}
          aria-label={t("backlog.previousPage")}
          disabled={disabled || page === 1}
          onClick={() => onPageChange(page - 1)}
        >
          <ChevronLeft size={17} aria-hidden="true" />
        </button>
        <span className="col-span-2 row-start-1 px-1 text-center text-xs font-medium text-content">
          {t("backlog.pageNumber", { page, pages: pageCount })}
        </span>
        <button
          type="button"
          className={buttonClass}
          aria-label={t("backlog.nextPage")}
          disabled={disabled || page === pageCount}
          onClick={() => onPageChange(page + 1)}
        >
          <ChevronRight size={17} aria-hidden="true" />
        </button>
        <button
          type="button"
          className={`${buttonClass} hidden sm:grid`}
          aria-label={t("backlog.lastPage")}
          disabled={disabled || page === pageCount}
          onClick={() => onPageChange(pageCount)}
        >
          <ChevronLast size={17} aria-hidden="true" />
        </button>
      </div>
    </nav>
  );
}
