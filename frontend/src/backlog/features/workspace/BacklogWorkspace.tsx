import type { BacklogControlsProps } from "../../entities/backlogControls";
import { useRef } from "react";
import type { BacklogPaginationProps } from "../../entities/backlogPagination";
import type { BacklogWorkListProps } from "../../entities/backlogWork";
import { BacklogWorkspacePanel } from "../../components/workspace/BacklogWorkspacePanel";
import { BacklogReorderingStatus } from "../../components/workspace/BacklogReorderingStatus";
import { BacklogWorkspaceError } from "../../components/workspace/BacklogWorkspaceError";
import { BacklogControls } from "../controls/BacklogControls";
import { BacklogWorkList } from "../work-list/BacklogWorkList";
import { BacklogPagination } from "../../components/work-list/BacklogPagination";

export function BacklogWorkspace({
  controls,
  list,
  error,
  pagination,
}: {
  controls: BacklogControlsProps;
  list: BacklogWorkListProps;
  error: string;
  pagination: BacklogPaginationProps;
}) {
  const workspace = useRef<HTMLDivElement>(null);
  return (
    <div ref={workspace} className="scroll-mt-24">
      <BacklogWorkspacePanel>
        <BacklogControls {...controls} />
        {list.reordering && <BacklogReorderingStatus />}
        {error && <BacklogWorkspaceError message={error} />}
        <BacklogWorkList {...list} />
        <BacklogPagination
          {...pagination}
          onPageChange={(page) => {
            pagination.onPageChange(page);
            workspace.current?.scrollIntoView({ block: "start" });
          }}
        />
      </BacklogWorkspacePanel>
    </div>
  );
}
