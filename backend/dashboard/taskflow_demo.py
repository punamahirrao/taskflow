"""Curated product-development content for the Advirid Taskflow demonstration."""

PHASES = (
    (
        "Foundation & identity",
        "Establish a secure product foundation and complete the first project journey.",
        (
            (
                "Register an account and create the first organization",
                "identity",
                "Registration validates passwords and creates membership atomically.",
            ),
            (
                "Sign in with email and refresh an expired access token",
                "identity",
                "Valid credentials create a session; refresh failures show a recoverable error.",
            ),
            (
                "Create projects with owners and delivery dates",
                "backend",
                "Project creation checks organization membership and rejects invalid date ranges.",
            ),
            (
                "Build the application shell and project selector",
                "frontend",
                "Authenticated navigation retains the selected project and supports an empty directory.",
            ),
            (
                "Separate local configuration from application source",
                "platform",
                "Environment templates document SQLite setup without committing local secrets.",
            ),
        ),
        "Agree API contracts before building screens; keep authentication changes in small reviews.",
    ),
    (
        "Backlog & work items",
        "Make product requirements actionable through a structured, searchable backlog.",
        (
            (
                "Create and edit stories, tasks, bugs and enhancements",
                "frontend",
                "Work-item forms validate title, priority, estimate and accessible project scope.",
            ),
            (
                "Connect initiatives, epics, stories and implementation tasks",
                "backend",
                "Parent links stay in the project and reject self-links and hierarchy cycles.",
            ),
            (
                "Assign work and expose member role labels",
                "collaboration",
                "Only eligible project members can be assigned and removed members remain attributable.",
            ),
            (
                "Search and filter the backlog without losing selection",
                "frontend",
                "Search, type, priority and assignee filters compose and have a useful empty state.",
            ),
            (
                "Rank backlog work and mark stories ready for planning",
                "planning",
                "Reordering persists rank and readiness remains independent of workflow status.",
            ),
        ),
        "Split large stories by user outcome and record acceptance criteria before planning.",
    ),
    (
        "Boards & workflows",
        "Visualize delivery with configurable workflows and accessible board interactions.",
        (
            (
                "Create Scrum and Kanban boards with project members",
                "collaboration",
                "Board ownership and membership respect project access and archive state.",
            ),
            (
                "Configure board columns and workflow status mappings",
                "backend",
                "Statuses appear in the intended column without duplicating workflow identities.",
            ),
            (
                "Move work across columns with persistent drag and drop",
                "frontend",
                "A saved move survives reload and failed saves restore the previous state.",
            ),
            (
                "Open and update work items directly from board cards",
                "frontend",
                "Card details retain project context and refresh the board after a successful save.",
            ),
            (
                "Add keyboard controls and work-in-progress guidance",
                "quality",
                "Board actions are keyboard accessible and column limits remain visible.",
            ),
        ),
        "Validate board behavior on a slow connection and pair on keyboard interaction reviews.",
    ),
    (
        "Sprints & capacity",
        "Adopt a monthly delivery cadence with explicit capacity and retrospective evidence.",
        (
            (
                "Plan sprint goals and monthly date windows",
                "planning",
                "Sprint end follows start and only one open active sprint exists per board.",
            ),
            (
                "Move ready backlog stories into sprint scope",
                "frontend",
                "Planning preserves work-item identity and shows committed story points.",
            ),
            (
                "Record member allocations and estimated capacity",
                "backend",
                "Allocation stays within 0–100 percent and per-member baselines are retained.",
            ),
            (
                "Account for project holidays and planned absence",
                "planning",
                "Capacity accounts for overlapping dates without double-counting absence.",
            ),
            (
                "Close sprints with velocity and retrospective notes",
                "quality",
                "Only completed work contributes to delivered points; unfinished work is carried deliberately.",
            ),
        ),
        "Reserve capacity for defects and agree carry-over decisions before closing the sprint.",
    ),
    (
        "Teams & collaboration",
        "Give each contributor clear permissions and traceable delivery conversations.",
        (
            (
                "Manage project owners, admins, members and viewers",
                "backend",
                "A viewer cannot mutate delivery data and project roles remain organization scoped.",
            ),
            (
                "Build a readable team directory with role and profile details",
                "frontend",
                "Team cards show names, roles and useful profile fields on narrow screens.",
            ),
            (
                "Discuss work with attributed task comments",
                "collaboration",
                "Comments retain author and timestamp and are visible only to authorized members.",
            ),
            (
                "Show field changes and status transitions in task history",
                "backend",
                "Activity records represent actual changes without exposing tokens or document contents.",
            ),
            (
                "Preserve work when a contributor leaves the project",
                "quality",
                "Removing access preserves tasks, comments and historical attribution.",
            ),
        ),
        "Keep decisions on the work item and verify member and viewer permissions in every review.",
    ),
    (
        "Documents & knowledge",
        "Keep requirements, design decisions and delivery evidence next to project work.",
        (
            (
                "Upload project requirements with metadata and size limits",
                "backend",
                "Upload validation reports unsupported or oversized inputs and records a downloadable file.",
            ),
            (
                "Organize project knowledge in nested folders",
                "frontend",
                "Folder navigation preserves project context and disallows invalid parent scope.",
            ),
            (
                "Separate personal documents from project libraries",
                "identity",
                "Private and project files have explicit ownership and cannot cross organization boundaries.",
            ),
            (
                "Store reference links beside project documents",
                "collaboration",
                "Resource links retain a descriptive name, URL and authorized folder.",
            ),
            (
                "Handle loading, empty and failed document requests",
                "quality",
                "A failed request shows retry guidance and never displays the previous project's files.",
            ),
        ),
        "Review document ownership during acceptance and keep requirements in a single maintained brief.",
    ),
    (
        "Roadmap & dependencies",
        "Connect delivery dates, parent work and dependencies in an interactive roadmap.",
        (
            (
                "Display project work on a dated roadmap",
                "frontend",
                "Work items have consistent start and due dates, readable labels and hierarchy.",
            ),
            (
                "Move and resize roadmap bars with saved dates",
                "frontend",
                "Moving preserves duration and resizing saves the exact selected boundary.",
            ),
            (
                "Link blockers and reject dependency cycles",
                "backend",
                "Dependencies remain directed and reject self-links, cycles and inaccessible work.",
            ),
            (
                "Connect related work without implying a blocking order",
                "backend",
                "Related links are symmetric and distinct from dependency edges.",
            ),
            (
                "Highlight delivery risks and overdue work",
                "planning",
                "Open blockers and overdue dates are visible without marking completed work as at risk.",
            ),
        ),
        "Review dependency readiness before committing dates and distinguish links from actual blockers.",
    ),
    (
        "Releases & delivery governance",
        "Trace release scope from goals and milestones through quality and product approval.",
        (
            (
                "Create releases linked to completed and planned work",
                "planning",
                "Release scope references existing project work rather than copies of tasks.",
            ),
            (
                "Associate delivery goals and milestone target dates",
                "collaboration",
                "Goals and milestones expose meaningful dates, owners and linked work.",
            ),
            (
                "Record ordered quality and product release approvals",
                "backend",
                "Approvals retain approver, decision, note and decision time.",
            ),
            (
                "Configure release workflow stages and rework transitions",
                "backend",
                "The workflow preserves planning, review, readiness and completion transitions.",
            ),
            (
                "Maintain reusable delivery readiness checklists",
                "quality",
                "Templates store a reusable brief and checklist without implying automatic project generation.",
            ),
        ),
        "Make release evidence easy to inspect and request quality sign-off before product approval.",
    ),
    (
        "Organization isolation & reliability",
        "Make organization switching dependable and prevent data leakage across company boundaries.",
        (
            (
                "Switch organizations with scoped membership checks",
                "identity",
                "Organization selection validates membership and clears stale project context.",
            ),
            (
                "Persist each organization's default project",
                "planning",
                "Defaults reference a project inside the membership's own organization.",
            ),
            (
                "Key shared query caches by identity and organization",
                "frontend",
                "Late responses cannot replace records from the newly selected organization.",
            ),
            (
                "Coordinate simultaneous token refresh requests",
                "backend",
                "Concurrent expired requests share a refresh and recover without a sign-out loop.",
            ),
            (
                "Record organization audit events and enforce viewer restrictions",
                "quality",
                "Administrative audit reads require owner or admin access and sensitive values are omitted.",
            ),
        ),
        "Exercise two organizations in every permission regression and test delayed API responses.",
    ),
    (
        "Dashboards, calendar & reporting",
        "Make delivery status understandable from portfolio overview to individual work.",
        (
            (
                "Show live project totals and task completion metrics",
                "backend",
                "Dashboard aggregates reflect visible organization data and handle zero-task projects.",
            ),
            (
                "Build My Work around assigned tasks and delivery dates",
                "frontend",
                "Personal work respects organization scope and separates completed and open items.",
            ),
            (
                "Display due work and sprint dates in the calendar",
                "frontend",
                "Calendar entries link to the correct task or sprint and retain project selection.",
            ),
            (
                "Calculate sprint velocity and capacity reports",
                "planning",
                "Charts derive their values from recorded sprint scope and delivered work.",
            ),
            (
                "Surface cycle time, blockers and overdue delivery risks",
                "quality",
                "Reports use valid created, started and completed timestamps and show actionable exceptions.",
            ),
        ),
        "Check chart totals against source work items and distinguish delivery measures from estimates.",
    ),
    (
        "AI-assisted estimation",
        "Turn readable requirements into reviewable estimates while preserving human control.",
        (
            (
                "Send authorized project documents to the estimator service",
                "identity",
                "The host checks project access and authenticates service-to-service requests.",
            ),
            (
                "Extract and chunk PDF, DOCX, TXT and Markdown text",
                "backend",
                "Text extraction handles paragraph boundaries and reports unreadable inputs clearly.",
            ),
            (
                "Process estimation runs with persisted progress and errors",
                "platform",
                "The worker records processing state, results and recoverable provider errors.",
            ),
            (
                "Review generated requirements and Fibonacci story points",
                "frontend",
                "A user can inspect estimated stories and totals before importing anything.",
            ),
            (
                "Import reviewed stories and epics without duplicate retries",
                "backend",
                "Only authorized ready-for-review runs are imported and the same run is recorded once.",
            ),
        ),
        "Review AI output against source requirements; keep credentials and provider calls out of fixtures.",
    ),
    (
        "Demo readiness & product hardening",
        "Prepare a credible year-end demonstration with accessible UI and dependable quality checks.",
        (
            (
                "Standardize theme tokens and English and Swedish labels",
                "frontend",
                "Core pages use shared labels and preserve readable colors across supported themes.",
            ),
            (
                "Save font and navigation preferences per organization",
                "frontend",
                "Preferences apply to the current user and company without changing another user's UI.",
            ),
            (
                "Complete keyboard and slow-network regression coverage",
                "quality",
                "Board, document and dialog flows have repeatable keyboard and failure-path checks.",
            ),
            (
                "Benchmark large backlog queries and close rendering regressions",
                "platform",
                "Performance findings include a reproducible dataset and measured acceptance threshold.",
            ),
            (
                "Rehearse release acceptance, backup restore and the product demo",
                "planning",
                "The release has reviewed evidence, a restore procedure and a concise presenter walkthrough.",
            ),
        ),
        "Keep the demo journey short, document remaining risks and protect time for year-end regression fixes.",
    ),
)

DEFECTS = (
    "Prevent repeated registration submissions from creating duplicate memberships",
    "Keep work-item edits after an API validation failure",
    "Restore a card's original column when a board move fails",
    "Reject a sprint end date earlier than its start date",
    "Prevent viewers from updating work through a direct API request",
    "Clear the previous project's document list after switching context",
    "Preserve roadmap duration when moving across a month boundary",
    "Retain approval order after refreshing release details",
    "Discard a late task response from the previously selected organization",
    "Exclude completed tasks from the overdue counter",
    "Return the existing import when an estimation request is retried",
    "Correct keyboard focus after closing a work-item dialog",
)

BACKLOG = (
    (
        "enhancement",
        "Virtualize very large board and backlog lists",
        "platform",
        "Benchmark windowed rendering against the year-one delivery dataset before adopting a library.",
    ),
    (
        "story",
        "Generate typed frontend clients from completed OpenAPI contracts",
        "backend",
        "Annotate remaining legacy views before generating and validating a shared API client.",
    ),
    (
        "research",
        "Evaluate OCR for scanned requirements documents",
        "backend",
        "Compare extraction quality, privacy, cost and failure handling; OCR is not yet implemented.",
    ),
    (
        "idea",
        "Explore AI-assisted test-case suggestions with human review",
        "quality",
        "Define validation and review controls before implementing the currently unavailable generation endpoint.",
    ),
    (
        "spike",
        "Evaluate a separate database for the estimator service",
        "platform",
        "Document migration, access boundaries, restore and operational trade-offs.",
    ),
    (
        "enhancement",
        "Expand keyboard coverage across planning screens",
        "quality",
        "Cover focus order, dialogs, shortcuts and visible selection with browser assertions.",
    ),
    (
        "story",
        "Define document retention and deletion policies",
        "identity",
        "Agree organization-specific retention requirements before scheduling any deletion.",
    ),
    (
        "research",
        "Design notification delivery preferences and retries",
        "collaboration",
        "Specify channels, consent, retry policy and observability before integrating a delivery provider.",
    ),
    (
        "idea",
        "Explore release notes drafted from approved scope",
        "planning",
        "Keep editorial review and clear source links before publishing generated text.",
    ),
    (
        "enhancement",
        "Publish performance budgets for high-volume project views",
        "platform",
        "Use repeatable API and rendering measurements with documented data size.",
    ),
    (
        "spike",
        "Assess real-time collaboration transport options",
        "backend",
        "Compare polling and event-driven updates without promising live synchronization.",
    ),
    (
        "task",
        "Prepare the next-quarter accessibility review checklist",
        "quality",
        "Collect known gaps and agree a prioritized review plan with product and QA.",
    ),
)
