# Advirid Technologies · Taskflow product demonstration

This scenario presents a year of Taskflow product development in the local
development database, as of **18 December 2026**. It updates the existing
**Advirid Technologies** organization (ID 1) and renames **Test Project** (ID 12)
to **Taskflow-Project**, retaining the project identity and its existing task IDs.

The history is curated demonstration data. It represents a plausible development
journey; it does not claim that simulated releases, approvals or contributor
activity actually happened. Existing user passwords are unchanged, and the
supporting fictional accounts have unusable passwords.

## Delivery story

There is one calendar-month sprint from January through December 2026. Eleven
sprints are closed; December is active through 31 December. Earlier work has
completed timestamps, definition-of-done checks and review history. December
contains completed, active, review, waiting and ready-to-start work.

| Month | Product increment |
| --- | --- |
| January | Foundation, registration, authentication and project creation |
| February | Backlog, work-item types, hierarchy, assignment and filtering |
| March | Scrum/Kanban boards, workflows and card interactions |
| April | Sprint planning, capacity, absence and retrospective reporting |
| May | Team permissions, comments, activity history and contributor changes |
| June | Documents, folders, personal files and resource links |
| July | Roadmap dates, resizing, dependencies and related work |
| August | Releases, goals, milestones, approvals and checklist templates |
| September | Organization isolation, scoped caches and session reliability |
| October | Dashboards, My Work, calendar and delivery reporting |
| November | Requirements extraction, AI estimation review and retry-safe imports |
| December | Themes, labels, preferences, accessibility, performance and demo readiness |

The main delivery board is **Taskflow · Product Delivery**. The project includes:

- 244 work items, spanning all nine supported work types.
- Four quarterly initiatives, twelve monthly epics and sixty feature stories.
- Linked implementation and verification tasks, defects, enhancements and spikes.
- Twelve next-quarter backlog items, including research and ideas that remain undelivered.
- Monthly sprint goals, capacity plans, delivery totals and retrospectives.
- Twelve monthly releases with quality and product approval steps.
- Four goals, four acceptance milestones and three reusable checklist templates.
- Dated comments and status history, with blockers and non-blocking related links.
- Requirements, engineering decisions, quality guidance and monthly review documents.

Punam remains the project owner and leads product/full-stack delivery. Supporting
demo contributors cover backend, frontend, QA, design, platform and product
analysis. Existing memberships remain, including the previous sample delivery
coordinator. Capacity plans include eligible contributors; read-only stakeholders
do not receive delivery capacity.

## Suggested presentation route

1. Select **Advirid Technologies**, then **Taskflow-Project**. Refresh the application if it was open while data was populated.
2. Open **Dashboard** to explain year-to-date completion, current delivery and risks.
3. Open **Team** to show project ownership, contributors and a read-only stakeholder.
4. Open **Boards → Taskflow · Product Delivery** and select December's sprint.
5. Inspect a story in Review: acceptance criteria, child tasks, definition of done, comments and history.
6. Open the waiting demo-readiness story and follow its linked blockers.
7. Open **Roadmap** to connect quarterly outcomes, monthly epics and delivery dates.
8. Open **Reports** to compare closed-sprint velocity with current scope and capacity.
9. Open **Releases**: contrast a completed monthly approval chain with December's requested changes and pending product approval.
10. Open **Documents** to inspect the product brief, architecture decisions, quality strategy and sprint reviews.
11. Finish with the next-quarter **Backlog**, distinguishing future options from delivered capabilities.

The document library also includes **Presenter walkthrough.md** and
**AI estimation input requirements.md**. Actual estimation still requires a
configured estimator API, worker and provider credentials; no provider results
are fabricated by this scenario.

## Preserved material

Existing uploaded files retain their file contents and document IDs. Their
folders are grouped under **99 · Previous project uploads**. Previous sample
boards are archived, and the old seventeen overlapping sprint records are
consolidated into twelve monthly sprints. All 161 original task IDs are reused
for curated work; the previous placeholder titles, comments and task history are
replaced by the connected scenario.

Other organizations and projects are outside the command's scope. Organization
ownership, existing login credentials and unrelated project work are retained.
Older shared planning records retain their other projects' links; obsolete links
to this project are replaced by the new monthly plan.
The selected project becomes the owner's organization-specific default project.

The original SQLite snapshot is stored in `backend/backups/`. Keep backups with
the corresponding document storage when moving the demo to another machine.

## Preview and repeat

From the repository root in PowerShell:

```powershell
$env:DJANGO_SETTINGS_MODULE = "config.settings.local_sqlite"
./backend/.venv/Scripts/python.exe -B backend/manage.py seed_taskflow_demo --organization-id 1 --project-id 12 --as-of 2026-12-18
```

The default is a read-only preview. Before the first application in another
checkout, back up the selected database and then add `--apply`:

```powershell
./backend/.venv/Scripts/python.exe -B backend/manage.py backup_database
./backend/.venv/Scripts/python.exe -B backend/manage.py seed_taskflow_demo --organization-id 1 --project-id 12 --as-of 2026-12-18 --apply
./backend/.venv/Scripts/python.exe -B backend/manage.py check_data_integrity
```

These IDs refer to this checkout; inspect the target database before using them
elsewhere. The command requires an existing project in the explicitly selected
Advirid Technologies organization and local SQLite settings with `DEBUG=True`.
Its writes run in one database transaction. A project-scoped audit marker makes
subsequent runs with the same date a no-op, preserving later user edits. A
different date/version is refused rather than silently rebuilding the history.

Focused regression coverage is in
`backend/test/dashboard/test_taskflow_demo.py`. Run it against an isolated test
database with `python -m pytest test/dashboard/test_taskflow_demo.py` from
`backend/`.
