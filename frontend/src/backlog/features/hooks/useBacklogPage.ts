import { useEffect, useMemo, useState } from "react";
import { getSprints } from "../../../features/tasks/api/sprints";
import type { Sprint, Task } from "../../../features/tasks/entities/task";
import { useAgileProjectScope } from "../../../common/features/agile/hooks/useAgileProjectScope";
import { useBacklogTasks } from "../../hooks/useBacklogTasks";
import type { BacklogMode } from "../../entities/backlogControls";
import { groupBacklogTasks, priorityOrder, type BacklogGroupBy } from "../agile/utils/backlog";
import { paginateBacklogGroups } from "../../utils/paginateBacklogGroups";
import type { BacklogPageSize } from "../../entities/backlogPagination";

export function useBacklogPage() {
  const scope = useAgileProjectScope();
  const agile = useBacklogTasks(scope.projectId);
  const [asOf] = useState(() => Date.now());
  const [mode, setMode] = useState<BacklogMode>("groom");
  const [groupBy, setGroupBy] = useState<BacklogGroupBy>("project");
  const [search, setSearch] = useState("");
  const [pagination, setPagination] = useState({
    projectId: scope.projectId,
    page: 1,
    pageSize: 50 as BacklogPageSize,
  });
  const [captureOpen, setCaptureOpen] = useState(false);
  const [sprints, setSprints] = useState<Sprint[]>([]);
  const [editingTaskId, setEditingTaskId] = useState<number | null>(null);

  useEffect(() => {
    let active = true;
    void Promise.resolve().then(async () => {
      if (!scope.projectId) {
        if (active) setSprints([]);
        return;
      }
      try {
        const result = await getSprints(scope.projectId);
        if (active) setSprints(result);
      } catch {
        if (active) setSprints([]);
      }
    });
    return () => {
      active = false;
    };
  }, [scope.projectId]);

  const backlog = useMemo(
    () =>
      agile.tasks
        .filter((task) =>
          `${task.title} ${task.description} ${task.tags.join(" ")}`
            .toLowerCase()
            .includes(search.toLowerCase()),
        )
        .sort(
          (a, b) =>
            a.rank - b.rank || priorityOrder(a.priority) - priorityOrder(b.priority) || a.id - b.id,
        ),
    [agile.tasks, search],
  );
  const epicRollups = useMemo(
    () =>
      new Map(
        agile.tasks
          .filter((task) => task.work_type === "epic" || task.work_type === "initiative")
          .map((epic) => {
            const children = agile.tasks.filter((task) => task.parent === epic.id);
            return [
              epic.id,
              {
                done: children.filter((task) => task.status === "done").length,
                total: children.length,
              },
            ] as const;
          }),
      ),
    [agile.tasks],
  );
  const grouped = groupBacklogTasks(backlog, scope.projects, groupBy);
  const visiblePage = paginateBacklogGroups(
    grouped,
    pagination.projectId === scope.projectId ? pagination.page : 1,
    pagination.pageSize,
  );
  // Keep the page valid when scope changes or polling removes the last page.
  if (pagination.projectId !== scope.projectId || pagination.page !== visiblePage.page) {
    setPagination({ ...pagination, projectId: scope.projectId, page: visiblePage.page });
  }
  const activeSprint = sprints.find((sprint) => sprint.is_active && !sprint.is_closed);
  const editingTask = agile.tasks.find((task) => task.id === editingTaskId) ?? null;
  const editingProject = editingTask
    ? scope.projects.find((project) => project.id === editingTask.project)
    : undefined;

  const openCapture = () => setCaptureOpen(true);
  return {
    openCapture,
    healthProps: { tasks: agile.tasks, backlog, asOf },
    workspaceProps: {
      controls: {
        mode,
        setMode,
        groupBy,
        setGroupBy: (value: BacklogGroupBy) => {
          setGroupBy(value);
          setPagination((current) => ({ ...current, page: 1 }));
        },
        search,
        setSearch: (value: string) => {
          setSearch(value);
          setPagination((current) => ({ ...current, page: 1 }));
        },
        pageSize: pagination.pageSize,
        setPageSize: (pageSize: BacklogPageSize) =>
          setPagination((current) => ({ ...current, pageSize, page: 1 })),
      },
      pagination: {
        page: visiblePage.page,
        pageCount: visiblePage.pageCount,
        from: visiblePage.from,
        to: visiblePage.to,
        total: visiblePage.total,
        disabled: agile.loading || agile.isReordering,
        onPageChange: (page: number) => setPagination((current) => ({ ...current, page })),
      },
      error: agile.error,
      list: {
        loading: agile.loading,
        backlog: visiblePage.items,
        tasks: agile.tasks,
        projects: scope.projects,
        groups: visiblePage.groups,
        activeSprint,
        sprintBusy: false,
        epicRollups,
        onCapture: openCapture,
        onReorder: (taskIds: number[]) => void agile.reorder(taskIds),
        reordering: agile.isReordering,
        onUpdate: agile.update,
        onEdit: setEditingTaskId,
      },
    },
    captureProps: captureOpen
      ? {
          projects: scope.projects,
          defaultProjectId: scope.projectId,
          onClose: () => setCaptureOpen(false),
          onCreated: (task: Task) => agile.setTasks((current) => [...current, task]),
        }
      : null,
    editorProps:
      editingTask && editingProject
        ? {
            task: editingTask,
            project: editingProject,
            candidates: agile.tasks,
            onClose: () => setEditingTaskId(null),
            onSave: (changes: Partial<Task>) => agile.update(editingTask.id, changes),
          }
        : null,
  };
}
