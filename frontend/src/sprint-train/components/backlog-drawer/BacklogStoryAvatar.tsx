import { useTranslation } from "../../../common/shared/i18n/hooks/useTranslation";
import Avatar from "../../../common/components/Avatar";
import type { Task } from "../../../features/tasks/entities/task";

export function BacklogStoryAvatar({ task }: { task: Task }) {
  const { t } = useTranslation();
  return (
    <Avatar
      name={task.assignee_name || t("sprintTrain.unassigned")}
      photoUrl={task.assignee_photo_url}
      placeholder={task.assignee == null}
      size={24}
    />
  );
}
