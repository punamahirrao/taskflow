import type { groupBacklogTasks } from "../features/agile/utils/backlog";
import type { BacklogPageSize } from "../entities/backlogPagination";

export function paginateBacklogGroups(
  groups: ReturnType<typeof groupBacklogTasks>,
  requestedPage: number,
  pageSize: BacklogPageSize,
) {
  // Page the displayed group order once, so the limit applies across all groups.
  const ordered = groups.flatMap(([, tasks]) => tasks);
  const total = ordered.length;
  const pageCount = Math.max(1, Math.ceil(total / pageSize));
  const page = Math.max(1, Math.min(requestedPage, pageCount));
  const offset = (page - 1) * pageSize;
  const items = ordered.slice(offset, offset + pageSize);
  const visibleIds = new Set(items.map((task) => task.id));
  return {
    page,
    pageCount,
    total,
    from: total ? offset + 1 : 0,
    to: offset + items.length,
    items,
    groups: groups
      .map(
        ([name, tasks, key]) =>
          [name, tasks.filter((task) => visibleIds.has(task.id)), key] as const,
      )
      .filter(([, tasks]) => tasks.length > 0),
  };
}
