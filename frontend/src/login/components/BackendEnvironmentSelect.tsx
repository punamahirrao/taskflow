import {
  BACKEND_ENVIRONMENTS,
  getBackendEnvironment,
  getBackendEnvironmentLabel,
  setBackendEnvironment,
  type BackendEnvironment,
} from "../../common/api/environment";
import { clearAuthSession } from "../../common/store/auth";

export function BackendEnvironmentSelect() {
  const environment = getBackendEnvironment();
  if (BACKEND_ENVIRONMENTS.length === 1) return null;

  function changeEnvironment(value: BackendEnvironment) {
    if (value === environment) return;
    clearAuthSession();
    setBackendEnvironment(value);
    window.location.reload();
  }

  return (
    <div>
      <label className="flex items-center gap-2 text-xs font-medium text-[var(--theme-muted)]">
        Environment
        <select
          aria-label="Backend environment"
          className="rounded-md border border-[var(--project-dialog-border)] bg-[var(--project-card-surface)] px-2.5 py-1.5 text-sm text-[var(--auth-label-text)] shadow-sm outline-none focus-visible:ring-2 focus-visible:ring-[var(--auth-focus)]"
          onChange={(event) => changeEnvironment(event.target.value as BackendEnvironment)}
          value={environment}
        >
          {BACKEND_ENVIRONMENTS.map((item) => (
            <option key={item} value={item}>
              {getBackendEnvironmentLabel(item)}
            </option>
          ))}
        </select>
      </label>
    </div>
  );
}
