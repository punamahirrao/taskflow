import { SurfacePage } from "../common/components/styled";
import { ArrowLeft } from "lucide-react";
import { useNavigate, useParams } from "react-router-dom";
import { useProjectSharing } from "./features/sharing/hooks/useProjectSharing";
import { AddProjectMemberForm } from "./sections/sharing/AddProjectMemberForm";
import { ProjectMembersTable } from "./sections/sharing/ProjectMembersTable";
import { useTranslation } from "../common/shared/i18n/hooks/useTranslation";
import { useProjectContext } from "../common/features/projects/context/useProjectContext";

export default function ShareProjectPage() {
  const { t } = useTranslation();
  const { id } = useParams();
  const navigate = useNavigate();
  const { select } = useProjectContext();
  const state = useProjectSharing(id);
  const {
    project,
    roles,
    choices,
    setChoices,
    query,
    setQuery,
    picked,
    setPicked,
    newRole,
    setNewRole,
    listOpen,
    setListOpen,
    loading,
    error,
    actionError,
    busyId,
    candidates,
    memberRows,
    userName,
    remove,
    commitRole,
    addPicked,
  } = state;

  if (loading)
    return (
      <main role="status" className="p-8 text-sm text-gray-500">
        {t("shareProject.loading")}
      </main>
    );
  if (error || !project)
    return (
      <main className="p-8">
        <p role="alert" className="text-sm text-red-600">
          {error || t("shareProject.notFound")}
        </p>
      </main>
    );

  return (
    <SurfacePage>
      <div className="mx-auto max-w-7xl">
        <button
          type="button"
          onClick={() => {
            select(project.id);
            navigate("/projects");
          }}
          className="mb-4 flex items-center gap-2 text-sm text-gray-600 hover:text-gray-900"
        >
          <ArrowLeft size={16} aria-hidden="true" />
          {t("shareProject.backTo", { name: project.name })}
        </button>
        <header className="mb-6">
          <h1 className="text-2xl font-semibold text-purple-400">
            {t("shareProject.title", { name: project.name })}
          </h1>
          <p className="mt-1 text-sm text-gray-500">{t("shareProject.subtitle")}</p>
        </header>
        {roles.length === 0 ? (
          <p role="alert" className="text-sm text-red-600">
            {t("shareProject.ownerOnly")}
          </p>
        ) : (
          <>
            <AddProjectMemberForm
              roles={roles}
              query={query}
              setQuery={setQuery}
              picked={picked}
              setPicked={setPicked}
              listOpen={listOpen}
              setListOpen={setListOpen}
              candidates={candidates}
              newRole={newRole}
              setNewRole={setNewRole}
              busy={busyId !== null}
              onAdd={() => void addPicked()}
              userName={userName}
            />
            {actionError && (
              <p role="alert" className="mb-3 text-sm text-red-600">
                {actionError}
              </p>
            )}
            <ProjectMembersTable
              rows={memberRows}
              roles={roles}
              choices={choices}
              setChoices={setChoices}
              busyId={busyId}
              onCommit={(user, current, selected) => void commitRole(user, current, selected)}
              onRemove={(user) => void remove(user)}
              userName={userName}
            />
          </>
        )}
      </div>
    </SurfacePage>
  );
}
