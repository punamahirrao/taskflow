import { useTranslation } from "../../../common/shared/i18n/hooks/useTranslation";
import { BACKLOG_PAGE_SIZES, type BacklogPageSize } from "../../entities/backlogPagination";

export function BacklogPageSizeSelect({
  value,
  onChange,
}: {
  value: BacklogPageSize;
  onChange: (value: BacklogPageSize) => void;
}) {
  const { t } = useTranslation();
  return (
    <label className="flex flex-wrap items-center gap-2 text-xs text-muted">
      {t("backlog.recordsPerPage")}
      <select
        value={value}
        onChange={(event) => onChange(Number(event.target.value) as BacklogPageSize)}
        className="rounded-lg border border-line bg-surface px-2 py-2 text-xs font-medium text-content"
      >
        {BACKLOG_PAGE_SIZES.map((size) => (
          <option key={size} value={size}>
            {size}
          </option>
        ))}
      </select>
    </label>
  );
}
