import { useTranslation } from "../../../common/shared/i18n/hooks/useTranslation";
import { Detail } from "./Detail";
import type { SprintStoryDetailsDrawerProps } from "../../entities/storyDetails";
import Avatar from "../../../common/components/Avatar";

export function StoryAssigneeField({ task }: Pick<SprintStoryDetailsDrawerProps, "task">) {
  const { t } = useTranslation();
  return (
    <Detail label={t("sprintTrain.assignedTo")}>
      <span className="inline-flex items-center gap-2">
        <Avatar
          name={task.assignee_name || t("sprintTrain.unassigned")}
          photoUrl={task.assignee_photo_url}
          placeholder={task.assignee == null}
          size={28}
        />
        {task.assignee_name || t("sprintTrain.unassigned")}
      </span>
    </Detail>
  );
}
