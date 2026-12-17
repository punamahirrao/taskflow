import { Plus } from "lucide-react";
import { useRef, useState } from "react";
import { useProjectContext } from "../../../features/projects/context/useProjectContext";
import { QuickCaptureDialog } from "../../../../backlog/features/quick-capture/QuickCaptureDialog";

export function HeaderCreateTask() {
  const createTaskRef = useRef<HTMLButtonElement>(null);
  const { projects, selectedId, loading: projectsLoading } = useProjectContext();
  const selectedProject = projects.find((project) => project.id === selectedId);
  const canCreateTask =
    !projectsLoading &&
    selectedProject &&
    selectedProject.status !== "archived" &&
    ["owner", "admin", "member"].includes(selectedProject.my_role ?? "");
  const [captureProjectId, setCaptureProjectId] = useState<number | null>(null);
  const captureProject = projects.find((project) => project.id === captureProjectId);
  return (
    <>
      <button
        ref={createTaskRef}
        type="button"
        className="topbar-icon topbar-create-task"
        aria-label="Create task"
        aria-haspopup="dialog"
        title={
          canCreateTask
            ? `Create task in ${selectedProject.name}`
            : selectedProject
              ? "Task creation is unavailable for this project"
              : "Select a project to create a task"
        }
        disabled={!canCreateTask}
        onClick={() => {
          if (canCreateTask) setCaptureProjectId(selectedProject.id);
        }}
      >
        <Plus size={28} strokeWidth={2.5} aria-hidden="true" />
      </button>
      {captureProject && (
        <QuickCaptureDialog
          key={captureProject.id}
          projects={[captureProject]}
          defaultProjectId={captureProject.id}
          taskOnly
          onClose={() => {
            setCaptureProjectId(null);
            createTaskRef.current?.focus();
          }}
          onCreated={() => undefined}
        />
      )}
    </>
  );
}
