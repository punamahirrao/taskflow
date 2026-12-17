import type { Project } from "../../common/entities/project";
import type { Task } from "../../features/tasks/entities/task";

export interface QuickCaptureDialogProps {
  projects: Project[];
  defaultProjectId: number | null;
  taskOnly?: boolean;
  onClose: () => void;
  onCreated: (task: Task) => void;
}
