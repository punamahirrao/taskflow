# React + TypeScript + Vite

## Docker image and GitHub Actions

The frontend-only workflow in `.github/workflows/frontend-docker.yml` runs for
pushes and pull requests that change `frontend/` or the workflow itself. It also
supports manual runs through GitHub Actions. Its flow is:

```text
Build → Test → Create Docker Image / Push to ECR → Deploy to ECS
```

Each stage is a separate job in the GitHub Actions UI and waits for the preceding
stage to succeed. Build runs `npm run build`; Test runs `npm test` (unit and roadmap
tests). Create Docker Image builds and smoke-tests the container, then publishes
the tested image directly to Amazon ECR on the repository's default branch.
Deploy updates the existing ECS service to the published image, waits for service
stability, and verifies that the intended task-definition revision completed.
Configure the ECS variables and additional IAM permissions in the
[ECS deployment guide](../docs/FRONTEND-ECS-DEPLOYMENT.md) before the first
automated deployment. The manual frontend deployment has been confirmed working;
the new automated Deploy job still needs its first AWS run.

The multi-stage Dockerfile installs dependencies with `npm ci`, runs the TypeScript
and Vite production build, and copies only the generated assets into an Nginx
runtime image. Nginx listens on port 8080 and supports React Router deep links.
The smoke check verifies `/health`, the page, a deep link, a static file, and a
missing asset. Existing application quality checks remain in `quality.yml`.

Pushes and manual runs on the default branch publish to ECR using GitHub OIDC.
Pull requests and other branches only build and test; they do not authenticate to
AWS. The image version is `<commit SHA>-<run ID>-<run attempt>`, so reruns have
distinct tags. Images are pushed directly from the GitHub-hosted runner to ECR,
without a local archive or downloadable artifact. The published image URI appears
in the job summary and is available as the Docker job's `image_uri` output.

Before a publishing run, create the private ECR repository and OIDC role described
in [the ECR setup guide](../docs/FRONTEND-ECR.md). Configure these GitHub repository
variables under Settings → Secrets and variables → Actions → Variables:

| Variable | Value |
| --- | --- |
| `AWS_REGION` | AWS region containing the ECR repository, for example `eu-north-1`. |
| `AWS_ROLE_ARN` | ARN of the IAM role that GitHub may assume to publish images. |
| `ECR_REPOSITORY` | Repository name, not its full URI. Defaults to `taskflow-frontend`. |

ECR publishing needs the ECR permissions in the setup guide. The Deploy job also
needs the scoped ECS and PassRole permissions in the ECS deployment guide.
No long-lived AWS access keys are stored in GitHub. Missing AWS configuration
fails publishing runs with a clear error; pull request checks do not require it.

Set the GitHub repository variable `VITE_API_BASE_URL_CLOUD` to the backend origin,
for example `https://api.example.com` (without `/api`). Until it is configured,
the workflow uses `https://api.example.invalid` to validate the image build;
API-backed features will not work with that placeholder. Optional repository
variables are `VITE_GOOGLE_CLIENT_ID` and `VITE_MICROSOFT_CLIENT_ID`.

These are public, build-time settings. Changing container environment variables
after the image is built does not change the frontend configuration; rebuild the
image when these values change. Never pass secrets as `VITE_` build arguments.
The Docker build context excludes local `.env` files and dependencies.

To build and run from the repository root with Docker Desktop running:

```powershell
docker build --build-arg VITE_API_BASE_URL_CLOUD=https://api.example.com -t taskflow-frontend:local ./frontend
docker run --rm --name taskflow-frontend-local -p 127.0.0.1:8080:8080 taskflow-frontend:local
```

Open `http://localhost:8080`. Use an actual reachable backend origin for working
API features, and allow the frontend origin in that backend's CORS settings.
You can use `https://api.example.invalid` for a frontend-only build check.

For an optional manual backup of a locally built image, run this script from the
repository root after building the image. GitHub Actions does not run this script:

```powershell
.\frontend\scripts\export-docker-image.ps1
```

The default output folder is `C:\MyProject\tf_docker_images`, outside the Git
repository. The latest export is always `taskflow-frontend.tar`. On subsequent
exports, the previous file is renamed, for example
`taskflow-frontend-20261219-104057-123Z.tar`, using its previous modification time
in UTC. Existing timestamped backups are retained. The script finishes saving the
new image before renaming the old file, so an export failure preserves the current
archive. You can override the image and folder with `-Image` and `-OutputDirectory`.

Restore the latest image into Docker with:

```powershell
docker image load --input C:\MyProject\tf_docker_images\taskflow-frontend.tar
```

The GitHub workflow publishes directly to ECR and does not read or overwrite these
local archives. The export script remains available only for manual local backups.

## Source layout

Keep the page entry point at the root of its feature. Group implementation files by
their role and create subfolders when the feature needs them.

```text
src/
  register/
    RegisterPage.tsx        Page composition
    api/                    Registration request
    components/             Registration form and fields
    entities/               Registration data types
    features/auth/hooks/    Validation, submission, and feedback
  features/tasks/           Work-item APIs, components, types, and hooks used across pages
  common/
    api/                    Request client and shared RTK Query configuration
    components/styled/      Reusable styled page and UI primitives
    sections/auth/          Shared sign-in and registration UI
    store/                  Redux store factory, session lifecycle, and typed hooks
    App.styles.ts           Theme tokens and global styles
    common.css              Tailwind entry point and theme mappings
```

Use colocated `*.styles.ts` files for feature styling and the shared styled
primitives for recurring layouts and controls. Use Tailwind utilities for simple
one-off spacing and alignment. Keep SVGs and other static files in `assets/`, and
icon registries or custom icon components in `icons/` where a feature uses them.

Feature-owned APIs use `queryApi.injectEndpoints` so server responses share a
single Redux cache. Key user and organization queries by their scope. Use slices
for shared client state such as the session, theme, notifications, and project
selection. Keep sensitive form inputs and temporary UI state inside their feature
components. The production app and Storybook use the same store factory.

## Labels

All UI text is kept in one place: `src/common/shared/i18n/labels/`, one file per page (`dashboard.ts`,
`sprint-train.ts`, ...) plus `common.ts` for shared text. Each file declares flat `"<prefix>.<name>"` keys with
`defineLabels({ ...english }, { ...optional swedish })`; Swedish falls back to English when a key is missing.
Use a label in code instead of a literal string:

```tsx
const { t } = useTranslation(); // src/common/shared/i18n/hooks/useTranslation
<h2>{t("settings.title")}</h2>;
t("projects.taskCount", { count: 3 }); // "{count}" placeholders are filled from the params
```

Outside React (api, hooks, utils) use `translate(key, params)` from `src/common/shared/i18n/translate`.

## Organization navigation

Authenticated pages share an organization and project selector. Organization
Settings manages the companies an account can access and displays its configured
membership limit (two by default). Switching
organizations clears the selected project and reloads the application; projects,
boards, tasks, and documents are scoped to the active organization.

Selecting a project opens Dashboard with that project selected. The former
project detail page has been removed; old `/project/:id` links select the project
and redirect to Dashboard. Edit and Share remain available in Projects for the
selected project's owners and admins. Boards, Calendar, Documents, and workflow
settings remain available through their existing navigation.

The sidebar links to Dashboard, My Work, Projects, Backlog, Boards, planning,
documents, reports, and Settings. User accounts are available under
Settings → Users & Teams → Users. Team management is under Users & Teams → Teams;
workflow configuration is under Work Management → Workflow Designer. Appearance
and language share Personal Settings → Preferences, and template options live
under Templates Library. Old settings URLs redirect to these locations.
My Work lives in `src/my-work`; shared
organization section pages live in `src/common/components`.

Administration also contains Billing & Subscription, Audit Logs, and Configure
Taskflow (`/settings/administration/configure-taskflow`). Configure Taskflow lists
all 20 left-menu items with their original names/icons and editable fields.
Expand a row to pick an icon, save to update the sidebar, or reset to restore
the defaults. Preferences are saved per account and organization. The shared
navigation catalog and provider live in `src/common/features/navigation`.

Settings → Administration → Font & Size selects a local installed font and a
12–24 px base text size, with a draft preview and Apply/Reset controls. The
defaults are Segoe UI and 16 px. Use Load installed fonts to request the browser's
local-font listing permission; detected font names and manual entry are also
supported. Preferences are saved per user and organization. No web fonts are
downloaded. Typography helpers and the authenticated provider live in
`src/common/features/typography`.

Typography uses the root size for rem-based text and
`calc(<size>px * var(--taskflow-font-scale, 1))` for fixed-pixel CSS. Arbitrary
Tailwind pixel text utilities use the same scale variable. Keep new font sizes
compatible with these controls.

The Dashboard shows live organization totals: projects, completed tasks, pending
tasks (to do and in progress), and task completion rate. The completion rate is
the rounded percentage of tasks marked done, or 0% when there are no tasks.
Statistics use the existing project and per-project task endpoints; monthly
trends and team productivity are not tracked. Failed requests show an error and
a retry action instead of misleading zero totals.

This template provides a minimal setup to get React working in Vite with HMR and some ESLint rules.

Currently, two official plugins are available:

- [@vitejs/plugin-react](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react) uses [Oxc](https://oxc.rs)
- [@vitejs/plugin-react-swc](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react-swc) uses [SWC](https://swc.rs/)

## React Compiler

The React Compiler is not enabled on this template because of its impact on dev & build performances. To add it, see [this documentation](https://react.dev/learn/react-compiler/installation).

## Expanding the ESLint configuration

If you are developing a production application, we recommend updating the configuration to enable type-aware lint rules:

```js
export default defineConfig([
  globalIgnores(["dist"]),
  {
    files: ["**/*.{ts,tsx}"],
    extends: [
      // Other configs...

      // Remove tseslint.configs.recommended and replace with this
      tseslint.configs.recommendedTypeChecked,
      // Alternatively, use this for stricter rules
      tseslint.configs.strictTypeChecked,
      // Optionally, add this for stylistic rules
      tseslint.configs.stylisticTypeChecked,

      // Other configs...
    ],
    languageOptions: {
      parserOptions: {
        project: ["./tsconfig.node.json", "./tsconfig.app.json"],
        tsconfigRootDir: import.meta.dirname,
      },
      // other options...
    },
  },
]);
```

You can also install [eslint-plugin-react-x](https://npmx.dev/package/eslint-plugin-react-x) and [eslint-plugin-react-dom](https://npmx.dev/package/eslint-plugin-react-dom) for React-specific lint rules:

```js
// eslint.config.js
import reactX from "eslint-plugin-react-x";
import reactDom from "eslint-plugin-react-dom";

export default defineConfig([
  globalIgnores(["dist"]),
  {
    files: ["**/*.{ts,tsx}"],
    extends: [
      // Other configs...
      // Enable lint rules for React
      reactX.configs["recommended-typescript"],
      // Enable lint rules for React DOM
      reactDom.configs.recommended,
    ],
    languageOptions: {
      parserOptions: {
        project: ["./tsconfig.node.json", "./tsconfig.app.json"],
        tsconfigRootDir: import.meta.dirname,
      },
      // other options...
    },
  },
]);
```

## Maintainability and data profiles

See [database/preprod setup and architecture decisions](../docs/DATABASE-AND-PREPROD.md). Run `npm run check` and `npm run build` before submitting changes. Preprod runs with `npm run dev:preprod`; test data uses `npm run dev:test`. Both connect to separate local APIs.
