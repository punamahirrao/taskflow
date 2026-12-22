import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

beforeEach(() => {
  vi.resetModules();
  vi.stubEnv("VITE_CLOUD_ONLY", "false");
  const values = new Map<string, string>();
  vi.stubGlobal("sessionStorage", {
    getItem: (key: string) => values.get(key) ?? null,
    setItem: (key: string, value: string) => values.set(key, value),
  });
});

afterEach(() => {
  vi.unstubAllEnvs();
  vi.unstubAllGlobals();
});

describe("backend selection", () => {
  it("keeps SQLite and MySQL choices in local development", async () => {
    vi.stubEnv("DEV", true);
    vi.stubEnv("VITE_API_BASE_URL_LOCAL_SQLITE", "http://127.0.0.1:8000");
    vi.stubEnv("VITE_API_BASE_URL_LOCAL_SQL", "http://127.0.0.1:8003");
    const api = await import("./environment");
    expect(api.BACKEND_ENVIRONMENTS).toEqual(["local-sqlite", "cloud", "local-sql"]);
    expect(api.getBackendEnvironment()).toBe("local-sqlite");
    expect(api.getApiBaseUrl()).toBe("http://127.0.0.1:8000");
    api.setBackendEnvironment("local-sql");
    expect(api.getBackendEnvironment()).toBe("local-sql");
    expect(api.getApiBaseUrl()).toBe("http://127.0.0.1:8003");
  });

  it("ignores a saved local selection and uses the hosted API in production", async () => {
    vi.stubEnv("DEV", false);
    vi.stubEnv("VITE_API_BASE_URL_CLOUD", "https://api.example.test");
    sessionStorage.setItem("taskflow:backend-environment", "local-sqlite");
    const api = await import("./environment");
    expect(api.BACKEND_ENVIRONMENTS).toEqual(["cloud"]);
    expect(api.getBackendEnvironment()).toBe("cloud");
    expect(api.getApiBaseUrl()).toBe("https://api.example.test");
    expect(() => api.setBackendEnvironment("local-sql")).toThrow("unavailable");
    expect(() => api.getApiBaseUrl("local-sqlite")).toThrow("unavailable");
  });

  it("routes Cloud on a local frontend to the separate local cloud API", async () => {
    vi.stubEnv("DEV", true);
    vi.stubEnv("MODE", "development");
    vi.stubEnv("VITE_API_BASE_URL_CLOUD", "");
    const api = await import("./environment");
    api.setBackendEnvironment("cloud");
    expect(api.getBackendEnvironment()).toBe("cloud");
    expect(api.getApiBaseUrl()).toBe("http://127.0.0.1:8004");
  });

  it("locks local development to Cloud when requested", async () => {
    vi.stubEnv("DEV", true);
    vi.stubEnv("VITE_CLOUD_ONLY", "true");
    vi.stubEnv("VITE_API_BASE_URL_CLOUD", "http://127.0.0.1:8004");
    sessionStorage.setItem("taskflow:backend-environment", "local-sqlite");
    const api = await import("./environment");
    expect(api.BACKEND_ENVIRONMENTS).toEqual(["cloud"]);
    expect(api.getBackendEnvironment()).toBe("cloud");
    expect(api.getApiBaseUrl()).toBe("http://127.0.0.1:8004");
    expect(() => api.setBackendEnvironment("local-sqlite")).toThrow("unavailable");
    expect(() => api.getApiBaseUrl("local-sql")).toThrow("unavailable");
  });

  it("does not fall back to a local API when production cloud configuration is missing", async () => {
    vi.stubEnv("DEV", false);
    vi.stubEnv("VITE_API_BASE_URL_CLOUD", "");
    const api = await import("./environment");
    expect(api.getBackendEnvironment()).toBe("cloud");
    expect(api.getApiBaseUrl()).toBe("");
  });
});
