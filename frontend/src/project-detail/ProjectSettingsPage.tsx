import { useState } from "react";
import { useParams } from "react-router-dom";
import { useProjectContext } from "../common/features/projects/context/useProjectContext";
import { useTranslation } from "../common/shared/i18n/hooks/useTranslation";
import { WorkflowConfigDialog } from "./components/WorkflowConfigDialog";
import WorkflowDesigner from "./workflow/WorkflowDesigner";

export default function ProjectSettingsPage() {
  const { id } = useParams();
  const projectId = Number(id);
  const { projects, loading } = useProjectContext();
  const { t } = useTranslation();
  const [configureWorkflow, setConfigureWorkflow] = useState(false);
  const project = projects.find((item) => item.id === projectId);

  if (loading) return <main className="p-8 text-sm text-slate-500">{t("common.loading")}</main>;
  if (!project)
    return <main className="p-8 text-sm text-rose-600">{t("projectDetail.notFound")}</main>;

  return (
    <main className="min-h-[calc(100dvh-70px)] min-w-0 w-full py-6">
      <section className="grid min-w-0 gap-6">
        <WorkflowDesigner projectId={project.id} />
        <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-slate-200 bg-white px-4 py-3">
          <div>
            <h3 className="text-sm font-semibold text-slate-900">Board columns</h3>
            <p className="text-xs text-slate-500">
              Map workflow stages to columns shown on project boards.
            </p>
          </div>
          <button
            type="button"
            disabled={project.my_role !== "owner" && project.my_role !== "admin"}
            onClick={() => setConfigureWorkflow(true)}
            className="rounded-lg border border-slate-300 px-3 py-2 text-sm font-semibold text-slate-700 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {t("boards.configureWorkflow")}
          </button>
        </div>
      </section>
      {configureWorkflow && (
        <WorkflowConfigDialog
          projectId={project.id}
          onClose={() => setConfigureWorkflow(false)}
          onSaved={() => undefined}
        />
      )}
    </main>
  );
}
