export const BACKEND_ENVIRONMENTS = ["local-sqlite", "cloud", "local-sql"] as const;

export type BackendEnvironment = (typeof BACKEND_ENVIRONMENTS)[number];

const storageKey = "taskflow:backend-environment";

export function getBackendEnvironment(): BackendEnvironment {
  const stored = typeof sessionStorage === "undefined" ? null : sessionStorage.getItem(storageKey);
  return BACKEND_ENVIRONMENTS.includes(stored as BackendEnvironment)
    ? (stored as BackendEnvironment)
    : "local-sqlite";
}

export function setBackendEnvironment(environment: BackendEnvironment) {
  sessionStorage.setItem(storageKey, environment);
}

export function getApiBaseUrl(environment = getBackendEnvironment()): string {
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
