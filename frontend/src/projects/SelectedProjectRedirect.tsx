import { useEffect } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { useProjectContext } from "../common/features/projects/context/useProjectContext";
import { useTranslation } from "../common/shared/i18n/hooks/useTranslation";

export default function SelectedProjectRedirect() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { projects, loading, error, select } = useProjectContext();
  const { t } = useTranslation();
  const projectId = Number(id);

  useEffect(() => {
    if (loading || error) return;
    if (projects.some((project) => project.id === projectId)) {
      select(projectId);
      navigate("/dashboard", { replace: true });
    } else {
      navigate("/projects", { replace: true });
    }
  }, [projects, loading, error, projectId, select, navigate]);

  return (
    <main className="p-8">
      {error ? (
        <>
          <p role="alert">{error}</p>
          <Link to="/projects">{t("app.projects")}</Link>
        </>
      ) : (
        <p role="status">{t("common.loading")}</p>
      )}
    </main>
  );
}
