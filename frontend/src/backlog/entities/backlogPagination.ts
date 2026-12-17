export const BACKLOG_PAGE_SIZES = [50, 100, 150, 200] as const;
export type BacklogPageSize = (typeof BACKLOG_PAGE_SIZES)[number];

export interface BacklogPaginationProps {
  page: number;
  pageCount: number;
  from: number;
  to: number;
  total: number;
  disabled: boolean;
  onPageChange: (page: number) => void;
}
