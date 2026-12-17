import { Pencil, Share2 } from "lucide-react";
import { Link } from "react-router-dom";
import type { Project } from "../../common/entities/project";
import { useTranslation } from "../../common/shared/i18n/hooks/useTranslation";

export function SelectedProjectActions({
  project,
  onEdit,
}: {
  project: Project;
  onEdit: () => void;
}) {
  const { t } = useTranslation();
  const actionClass =
    "inline-flex items-center gap-2 rounded-lg border border-line bg-surface px-3 py-2 text-sm font-medium text-content hover:bg-subtle";
  return (
    <section className="mb-6 flex flex-wrap items-center justify-between gap-3 rounded-xl border border-line bg-surface p-4">
      <h2 className="min-w-0 break-words text-sm font-semibold">{project.name}</h2>
      <div className="flex flex-wrap items-center gap-2">
        <button type="button" onClick={onEdit} className={actionClass}>
          <Pencil size={16} aria-hidden="true" />
          {t("projectDetail.header.edit")}
        </button>
        <Link to={`/project/${project.id}/share`} className={actionClass}>
          <Share2 size={16} aria-hidden="true" />
          {t("projectDetail.header.share")}
        </Link>
      </div>
    </section>
  );
}
