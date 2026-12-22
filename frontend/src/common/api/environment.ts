const supportedEnvironments = ["local-sqlite", "cloud", "local-sql"] as const;

export type BackendEnvironment = (typeof supportedEnvironments)[number];

const allowLocalChoices = import.meta.env.DEV && import.meta.env.VITE_CLOUD_ONLY !== "true";

export const BACKEND_ENVIRONMENTS: readonly BackendEnvironment[] = allowLocalChoices
  ? supportedEnvironments
  : ["cloud"];

const storageKey = "taskflow:backend-environment";

export function getBackendEnvironment(): BackendEnvironment {
  const stored = typeof sessionStorage === "undefined" ? null : sessionStorage.getItem(storageKey);
  return BACKEND_ENVIRONMENTS.includes(stored as BackendEnvironment)
    ? (stored as BackendEnvironment)
    : allowLocalChoices
      ? "local-sqlite"
      : "cloud";
}

export function setBackendEnvironment(environment: BackendEnvironment) {
  if (!BACKEND_ENVIRONMENTS.includes(environment)) {
    throw new Error("This backend environment is unavailable in this build.");
  }
  sessionStorage.setItem(storageKey, environment);
}

export function getApiBaseUrl(environment = getBackendEnvironment()): string {
  if (!BACKEND_ENVIRONMENTS.includes(environment)) {
    throw new Error("This backend environment is unavailable in this build.");
  }
  switch (environment) {
    case "local-sqlite":
      return (
        import.meta.env.VITE_API_BASE_URL_LOCAL_SQLITE ||
        import.meta.env.VITE_API_BASE_URL ||
        "http://127.0.0.1:8000"
      );
    case "local-sql":
      return import.meta.env.VITE_API_BASE_URL_LOCAL_SQL || "http://127.0.0.1:8003";
    case "cloud":
      return (
        import.meta.env.VITE_API_BASE_URL_CLOUD ||
        (import.meta.env.DEV && import.meta.env.MODE === "development"
          ? "http://127.0.0.1:8004"
          : "")
      );
  }
}

export function getBackendEnvironmentLabel(environment: BackendEnvironment) {
  switch (environment) {
    case "local-sqlite":
      return "Local · SQLite";
    case "local-sql":
      return "Local · MySQL";
    case "cloud":
      return "Cloud";
  }
}
