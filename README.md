# Taskflow

**Plan projects. Coordinate teams. Track delivery.**

Taskflow is a full-stack project management application for organizing work across
teams and organizations. It brings project dashboards, backlogs, Agile boards,
sprint planning, roadmaps, documents, and AI-assisted estimation into one workspace.

Built with React, TypeScript, and Django REST Framework, the application separates
organization access, project permissions, and personal preferences. An optional
AI estimation service turns requirements documents into estimates that users can
review and import into a project backlog.

[Features](#features) · [Screenshots](#screenshots) · [Getting started](#getting-started) · [Development checks](#development-checks) · [Documentation](#documentation)

## Features

| Area | Capabilities |
| --- | --- |
| Organizations and access | Organization switching, scoped project directories, memberships, and project owner, admin, member, and viewer roles. |
| Project visibility | Dashboards with project and task totals, completion metrics, and personal work views. |
| Work management | Backlogs, configurable board workflows, assignments, priorities, estimates, comments, and task history. |
| Planning and delivery | Sprints, capacity planning, roadmaps, calendars, releases, goals, and milestones. |
| Connected work | Parent and child work items, directed dependencies, related tasks, and blockers. |
| Documents | Project and personal documents, folders, and resource links. |
| AI-assisted estimation | Document text extraction, requirement analysis, story-point estimation, and reviewed story or epic imports. Requires the optional estimator service. |
| Personalization | Themes, English and Swedish labels, navigation preferences, and font controls. |
| Administration | User and team management, organization usage, and organization-scoped audit logs. |

## Screenshots

Explore Taskflow in this short animated walkthrough, then see screenshots of its
main project and delivery views.

![Animated walkthrough of the Taskflow application](docs/screenshots/taskflow.gif)

| Dashboard | My work |
| --- | --- |
| ![Taskflow dashboard with project and delivery metrics](docs/screenshots/tf_01_dashboard.png) | ![My work view with assigned tasks](docs/screenshots/tf_02_mywork.png) |
| Organization overview and delivery metrics. | Assigned work across projects. |

| Backlog | Sprint planning |
| --- | --- |
| ![Taskflow project backlog](docs/screenshots/tf_03_backlog.png) | ![Taskflow sprint planning view](docs/screenshots/tf_04_sprint.png) |
| Prioritized project work. | Sprint scope and planning. |

| Agile board | Board task details |
| --- | --- |
| ![Taskflow Agile board](docs/screenshots/tf_05_boards.png) | ![Agile board with task details open](docs/screenshots/tf_06_boards_and_task_details.png) |
| Work moving through workflow columns. | A work item with its details and activity. |

| Releases | Roadmap |
| --- | --- |
| ![Taskflow project releases](docs/screenshots/tf_07_releases.png) | ![Taskflow project roadmap](docs/screenshots/tf_09_roadmap.png) |
| Release planning and progress. | Planned work across the delivery timeline. |

| Documents | AI estimator |
| --- | --- |
| ![Taskflow project documents](docs/screenshots/tf_08_documents.png) | ![Taskflow AI estimation view](docs/screenshots/tf_10_ai_estimator.png) |
| Project files and reference material. | Requirements analysis and estimates. |

| Settings | Sign in |
| --- | --- |
| ![Taskflow settings](docs/screenshots/tf_11_settings.png) | ![Taskflow sign-in screen](docs/screenshots/tf_login.png) |
| Application and workspace preferences. | Account access. |

See the [screenshot guide](docs/screenshots/README.md) for the asset list and
image maintenance notes.

## Architecture

The React application calls the Django API, which owns authentication,
organization isolation, project access, and core work-management data. Estimation
requests pass through the Django API to a separately running estimator API and
worker. The host API validates and imports reviewed estimates into project work
items; the estimator service owns its processing records.

```text
React application
       |
       v
Django REST API ------------------> Database and document storage
       |
       | optional, authenticated service requests
       v
Estimator API + worker -----------> OpenAI API
```

The default local setup uses SQLite. PostgreSQL and MySQL settings are also
available. In the local estimator configuration, the host and estimator share the
selected SQLite database, with separate model ownership.

### Technology stack

| Layer | Technologies |
| --- | --- |
| Frontend | React, TypeScript, Vite, React Router |
| State and UI | Redux Toolkit, RTK Query, styled-components, Tailwind CSS |
| Backend | Django, Django REST Framework, Simple JWT |
| API documentation | drf-spectacular, OpenAPI, Swagger UI |
| Optional AI service | Django, document parsing, OpenAI API |
| Quality tooling | ESLint, TypeScript, Vitest, Storybook, Playwright, pytest, Cypress |

### Repository structure

```text
taskflow/
├── frontend/                React application, component stories, and UI tests
├── backend/                 Django API, domain models, migrations, and tests
├── ai-estimator-backend/    Optional estimation API and processing worker
├── Test/                    Standalone Cypress authentication checks
├── docs/                    Setup notes and screenshot assets
├── output/                  Architecture and data-model illustrations
└── .github/workflows/       Continuous integration checks
```

## Getting started

### Prerequisites

- Git.
- Python 3.13 and Node.js 24 with npm, matching the repository's CI baseline.
- Two terminal windows for the backend and frontend.

The commands below use PowerShell and start from the repository root in an
existing checkout. On macOS or Linux, use `.venv/bin/python` in place of
`.venv\Scripts\python.exe` and the equivalent shell environment syntax.

### 1. Configure and start the backend

```powershell
Set-Location backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.lock

if (!(Test-Path .env)) { Copy-Item .env.example .env }
```

Edit `backend/.env` and replace the sample `SECRET_KEY` with a long random value.
Keep existing local configuration when working in an already configured checkout.

Use the explicit SQLite profile for this quick start. It uses `backend/db.sqlite3`
even though the environment template includes a PostgreSQL connection example.

```powershell
$env:DJANGO_SETTINGS_MODULE = "config.settings.local_sqlite"
$env:TASKFLOW_DATA_ENV = "development"
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

For subsequent starts, run `./backend/run-local-sqlite.ps1` from the repository
root. Apply migrations after pulling changes that introduce new migrations.

For the cloud MySQL profile, run `./backend/run-cloud-profile.ps1` instead. It
starts the local API on port 8004; the local SQLite API uses port 8000. When
the cloud settings are already active, `python manage.py runserver` also
defaults to port 8004. An explicitly supplied port takes precedence.

### 2. Configure and start the frontend

In a second terminal, starting from the repository root:

```powershell
Set-Location frontend
if (!(Test-Path .env)) { Copy-Item .env.example .env }
npm ci
npm run dev
```

Open [Taskflow](http://localhost:5174). Select **Local · SQLite** on the login
screen and register an account with an organization name, or sign in with an
existing local account.

### Local service addresses

| Service | Address |
| --- | --- |
| Web application | [localhost:5174](http://localhost:5174) |
| Main API | [127.0.0.1:8000](http://127.0.0.1:8000) |
| Swagger UI | [127.0.0.1:8000/api/docs/](http://127.0.0.1:8000/api/docs/) |
| OpenAPI schema | [127.0.0.1:8000/api/schema/](http://127.0.0.1:8000/api/schema/) |
| Storybook, when started | [localhost:6006](http://localhost:6006) |
| Optional estimator API | [127.0.0.1:8100](http://127.0.0.1:8100) |

## Configuration

Environment templates are included in each application directory; local `.env`
files are ignored by Git. Keep server secrets in backend configuration. Variables
prefixed with `VITE_` are frontend configuration and must not contain secrets.

| Setting | Purpose |
| --- | --- |
| `SECRET_KEY` | Django signing secret. Replace the template value. |
| `DJANGO_SETTINGS_MODULE` | Selects a Django settings profile, such as `config.settings.local_sqlite`. |
| `TASKFLOW_DATA_ENV` | Selects the data environment; local development, test, and preprod use separate data profiles. |
| `DATABASE_URL` / environment-specific database URLs | Configure database connections for profiles that use them. The explicit local SQLite profile pins its database file. |
| `CORS_ALLOWED_ORIGINS` | Allowed browser origins for API requests. Include the frontend origin. |
| `VITE_API_BASE_URL` | Frontend API origin; defaults in the template to `http://127.0.0.1:8000`. |
| Google / Microsoft client IDs | Optional social sign-in configuration in both frontend and backend templates. |
| `AI_ESTIMATOR_SERVICE_URL` / `AI_ESTIMATOR_SERVICE_TOKEN` | Host connection and authentication for the optional estimator. |

For PostgreSQL, MySQL, cloud settings, and isolated test/preprod data, follow the
[backend architecture guide](backend/ARCHITECTURE.md) and
[database and environment guide](docs/DATABASE-AND-PREPROD.md).

### Optional AI estimator

Core project management can run without the estimator. To enable estimation:

1. Follow the [estimator setup guide](ai-estimator-backend/README.md) to create its virtual environment and local `.env` file.
2. Set `OPENAI_API_KEY` in the estimator configuration.
3. Use the same long random value for estimator `HOST_SERVICE_TOKEN` and host `AI_ESTIMATOR_SERVICE_TOKEN`.
4. Apply the estimator migrations to the selected shared database.
5. Start its API on port 8100 and `process_estimator_runs` worker in separate terminals.

Supported inputs include text-based PDF, DOCX, TXT, and Markdown documents.
Scanned PDFs require OCR outside the current pipeline. Generated estimates can
be reviewed and imported as stories or epics through the host API; repeated
imports of the same run reuse the recorded import. Automated test-case generation
is currently unavailable. Provider API usage is billed separately.

## Development checks

Run frontend checks from `frontend/`:

```powershell
npm run check
npm run build
```

`check` runs linting, TypeScript checks, unit tests, and roadmap logic tests.
For component development and browser-based story checks:

```powershell
npm run storybook
# Run the following separately from the interactive Storybook server:
npx playwright install chromium
npm run test-storybook
```

Run backend checks from `backend/`, using a configured test database:

```powershell
$env:DJANGO_SETTINGS_MODULE = "config.settings.development"
$env:TASKFLOW_DATA_ENV = "test"
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
.\.venv\Scripts\python.exe -m pytest test
```

CI runs the frontend checks, a production frontend build, component browser tests,
and backend checks against PostgreSQL. See the [quality workflow](.github/workflows/quality.yml).

The standalone Cypress project needs a running frontend and backend. From `Test/`:

```powershell
npm ci
npm run cypress:run -- --config baseUrl=http://localhost:5174
```

The URL override matches the current Vite port; the Cypress configuration defaults
to port 5173. Run browser scenarios that create or change records against
disposable test data.

## Documentation

| Guide | Contents |
| --- | --- |
| [Backend ECS deployment without a load balancer](docs/BACKEND-ECS-NO-LOAD-BALANCER.md) | Backend Docker image, separate release workflow, direct-task HTTPS, AWS setup, and frontend connection. |
| [Frontend guide](frontend/README.md) | Feature structure, shared state, organization navigation, labels, and styling conventions. |
| [Backend architecture](backend/ARCHITECTURE.md) | Domain boundaries, API routes, permissions, and database settings profiles. |
| [Database and environment guide](docs/DATABASE-AND-PREPROD.md) | Data isolation, sample scenarios, integrity checks, and backups. |
| [Taskflow demo walkthrough](docs/TASKFLOW-DEMO.md) | Advirid's year of monthly sprints, product history, and presenter route. |
| [Estimator setup](ai-estimator-backend/README.md) | Service configuration, document processing, and worker commands. |
| [Estimator architecture](docs/ai-estimator-architecture.md) | Estimation service architecture notes. |
| [Storybook guide](frontend/STORYBOOK.md) | Component stories, interaction tests, and accessibility checks. |
| [Screenshot guide](docs/screenshots/README.md) | Screenshot and animated walkthrough asset inventory. |

Architecture and schema illustrations are available in
[output/architecture](output/architecture/) and [output/pdf](output/pdf/).

## Contributing

Keep changes focused, follow the existing feature and domain conventions, and
include migrations for model changes. Run the relevant checks above and update
documentation when configuration or user-facing behavior changes. Pull requests
should explain the problem, resulting behavior, and validation performed.

## License

A license has not yet been specified in this repository.
