import { useTranslation } from "../../../common/shared/i18n/hooks/useTranslation";
import { AlertTriangle } from "lucide-react";
import type { SprintStoryDetailsDrawerProps } from "../../entities/storyDetails";
import { StoryDetailsTitle } from "./StoryDetailsTitle";
import { StoryStatusField } from "./StoryStatusField";
import { StoryPriorityField } from "./StoryPriorityField";

export function StoryDetailsHeader({
  task,
  onUpdate,
  onClose,
  hasOpenDependencies,
}: Pick<SprintStoryDetailsDrawerProps, "task" | "onUpdate" | "onClose" | "hasOpenDependencies">) {
  const { t } = useTranslation();
  return (
    <header className="border-b border-slate-200 bg-slate-50 p-5">
      <StoryDetailsTitle task={task} onUpdate={onUpdate} onClose={onClose} />
      <div className="mt-3 flex flex-wrap gap-2">
        <StoryStatusField task={task} onUpdate={onUpdate} />
        <StoryPriorityField task={task} onUpdate={onUpdate} />
        <label
          className={`inline-flex cursor-pointer items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-semibold ${task.blocked ? "bg-amber-100 text-amber-900" : "bg-slate-200 text-slate-700"}`}
        >
          <input
            type="checkbox"
            checked={task.blocked}
            onChange={(event) => onUpdate({ blocked: event.target.checked })}
            className="size-3.5 accent-amber-700"
          />
          {task.blocked && <AlertTriangle size={12} aria-hidden="true" />}
          {t("sprintTrain.blocked")}
        </label>
      </div>
      {hasOpenDependencies && (
        <p className="mt-2 text-xs text-amber-900">{t("boards.blockedDependencyHint")}</p>
      )}
    </header>
  );
}
