import type { BacklogGroupBy } from "../features/agile/utils/backlog";
import type { BacklogPageSize } from "./backlogPagination";

export type BacklogMode = "groom" | "estimate";
export interface BacklogControlsProps {
  mode: BacklogMode;
  setMode: (mode: BacklogMode) => void;
  groupBy: BacklogGroupBy;
  setGroupBy: (group: BacklogGroupBy) => void;
  search: string;
  setSearch: (value: string) => void;
  pageSize: BacklogPageSize;
  setPageSize: (value: BacklogPageSize) => void;
}
