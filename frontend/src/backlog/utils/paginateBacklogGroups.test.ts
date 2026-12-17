import { describe, expect, it } from "vitest";
import type { Task } from "../../features/tasks/entities/task";
import { paginateBacklogGroups } from "./paginateBacklogGroups";
import { reorderBacklogItems } from "./reorderBacklogItems";

const records = (start: number, count: number, project = 1) =>
  Array.from({ length: count }, (_, index) => ({ id: start + index, project }) as Task);

describe("backlog pages", () => {
  it.each([50, 100, 150, 200] as const)(
    "limits the entire grouped list to %i records and keeps the next page contiguous",
    (size) => {
      const firstGroup = records(1, 40);
      const secondGroup = records(41, 205, 2);
      const groups = [
        ["Catalog", firstGroup, "project-1"],
        ["Orders", secondGroup, "project-2"],
      ] as [string, Task[], string][];
      const first = paginateBacklogGroups(groups, 1, size);
      const next = paginateBacklogGroups(groups, 2, size);
      expect(first.items).toHaveLength(size);
      expect(first.groups[0][1]).toEqual(firstGroup);
      expect(first.groups[1][1]).toHaveLength(size - 40);
      expect(first.items.at(-1)?.id).toBe(size);
      expect(next.items[0]?.id).toBe(size + 1);
      expect(new Set([...first.items, ...next.items].map((task) => task.id)).size).toBe(
        first.items.length + next.items.length,
      );
      expect(first.total).toBe(245);
    },
  );

  it("keeps the last record reachable and clamps an obsolete page after data shrinks", () => {
    const groups = [["Catalog", records(1, 201), "project-1"]] as [string, Task[], string][];
    const last = paginateBacklogGroups(groups, 999, 100);
    expect(last).toMatchObject({ page: 3, pageCount: 3, from: 201, to: 201, total: 201 });
    expect(last.items.map((task) => task.id)).toEqual([201]);
    const filtered = paginateBacklogGroups([["Catalog", records(1, 4), "project-1"]], 3, 100);
    expect(filtered).toMatchObject({ page: 1, pageCount: 1, from: 1, to: 4, total: 4 });
  });

  it("reports an empty range without an invalid page or empty group headings", () => {
    expect(paginateBacklogGroups([], 4, 50)).toMatchObject({
      page: 1,
      pageCount: 1,
      from: 0,
      to: 0,
      total: 0,
      items: [],
      groups: [],
    });
  });

  it("reorders only visible slots so the API can preserve records on other pages", () => {
    const tasks = records(1, 125);
    const page = paginateBacklogGroups([["Catalog", tasks, "project-1"]], 2, 50);
    const reordered = reorderBacklogItems(page.items, 100, page.items[0]);
    expect(reordered).toEqual([100, ...Array.from({ length: 49 }, (_, index) => index + 51)]);
    expect(tasks.slice(0, 50).map((task) => task.id)).toEqual(
      records(1, 50).map((task) => task.id),
    );
    expect(tasks.slice(100).map((task) => task.id)).toEqual(
      records(101, 25).map((task) => task.id),
    );
  });
});
