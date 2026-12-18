import type { Task } from "../../../features/tasks/entities/task";
import { BoardTaskCardFrame } from "./BoardTaskCardFrame";
import { BoardTaskTitle } from "./BoardTaskTitle";
import { BoardTaskAssignee } from "./BoardTaskAssignee";
import { useTranslation } from "../../../common/shared/i18n/hooks/useTranslation";

export function BoardTaskCard({ task, onOpen }: { task: Task; onOpen: () => void }) {
  const { t } = useTranslation();
  const assignedName = task.assignee_name?.trim() || "Unassigned";
  return (
    <BoardTaskCardFrame taskId={task.id} title={task.title} onOpen={onOpen}>
      {task.blocked && (
        <span
          role="img"
          aria-label={t("sprintTrain.blocked")}
          title={t("boards.blockedIndicatorTitle")}
          className="absolute right-3 top-3 size-3 rounded-full bg-red-600 ring-2 ring-surface"
        />
      )}
      <BoardTaskTitle taskId={task.id} title={task.title} />
      <BoardTaskAssignee
        name={assignedName}
        photoUrl={task.assignee_photo_url}
        unassigned={task.assignee == null}
      />
    </BoardTaskCardFrame>
  );
}
