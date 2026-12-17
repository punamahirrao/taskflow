import { createGlobalStyle } from "styled-components";

export const AppShellStyles = createGlobalStyle`
.app-shell {
  --shell-header-height: 70px;
  --shell-sidebar-width: 244px;
  --shell-chrome-background: var(--theme-chrome, #122235);
  --shell-corner-radius: 20px;
  display: grid;
  grid-template-columns: var(--shell-sidebar-width) minmax(0, 1fr);
  min-height: 100vh;
  background: var(--shell-chrome-background);
  color: var(--theme-text);
  font-family: var(--taskflow-font-family, "Google Sans Flex", "Segoe UI", Arial, sans-serif);
  transition: grid-template-columns 0.2s ease;
}
.app-shell.sidebar-collapsed {
  --shell-sidebar-width: 76px;
  grid-template-columns: var(--shell-sidebar-width) minmax(0, 1fr);
}
.shell-body,
.shell-content {
  min-width: 0;
}
.shell-body {
  background: var(--shell-chrome-background);
}
.shell-content {
  min-height: calc(100dvh - var(--shell-header-height));
  background: var(--theme-canvas);
  border-radius: var(--shell-corner-radius) 0 0 0;
  overflow: clip;
}
.shell-content > main:not(.settings-layout):not(.sprint-train-page) {
  padding-inline: clamp(16px, 2.5vw, 36px);
}
.app-shell .platform-sidebar.shell-sidebar {
  position: sticky;
  top: 0;
  display: flex;
  flex-direction: column;
  height: 100dvh;
  padding: 22px 12px 12px;
  background: var(--shell-chrome-background) !important;
  color: var(--theme-chrome-text, #d9e3f0) !important;
  border: 0;
  z-index: 50;
}
.shell-brand {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 0 4px 24px 8px;
}
.app-shell .shell-sidebar .shell-brand a {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
  color: var(--theme-chrome-text, #fff) !important;
  background: transparent !important;
  box-shadow: none;
  font-size: calc(23px * var(--taskflow-font-scale, 1));
  font-weight: 700;
  letter-spacing: -0.8px;
  flex: 1;
}
.shell-brand .taskflow-logo {
  color: var(--theme-chrome-text, #f8fafc);
  --taskflow-logo-mark-size: 40px;
  --taskflow-logo-font-size: 23px;
  width: 100%;
}
.is-collapsed .shell-brand .taskflow-logo {
  width: 40px;
}
.sidebar-toggle {
  display: grid;
  place-items: center;
  width: 26px;
  height: 28px;
  flex-shrink: 0;
  border-radius: 6px;
  color: var(--theme-chrome-muted, #96aac3);
  cursor: pointer;
}
.sidebar-toggle:hover {
  color: #fff;
  background: var(--theme-subtle-chrome, #243b53);
}
.shell-navigation {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  scrollbar-width: thin;
  scrollbar-color: var(--theme-border-chrome, #3b506a) transparent;
  padding-bottom: 12px;
}
.app-shell .shell-sidebar nav .shell-nav-link {
  display: flex;
  align-items: center;
  gap: 12px;
  width: 100%;
  min-height: 39px;
  padding: 9px 13px;
  margin: 2px 0;
  border-radius: 7px;
  color: var(--theme-chrome-text, #c8d6e9) !important;
  font-size: calc(13px * var(--taskflow-font-scale, 1));
  text-align: left;
  background: transparent !important;
  box-shadow: none;
  cursor: pointer;
}
.shell-nav-link svg {
  flex-shrink: 0;
}
.shell-nav-link > span {
  min-width: 0;
  overflow-wrap: anywhere;
}
.app-shell .shell-sidebar nav .shell-nav-link:hover {
  background: var(--theme-subtle-chrome, #20374f) !important;
  color: var(--theme-chrome-text, white) !important;
}
.app-shell .shell-sidebar nav .shell-nav-link.active {
  background: var(--theme-nav-active, #315b96) !important;
  color: var(--theme-nav-active-text, white) !important;
  font-weight: 600;
  box-shadow: inset 3px 0 var(--theme-accent, #8bb5ff);
}
.shell-nav-link:focus-visible,
.organization-switcher button:focus-visible,
.sidebar-toggle:focus-visible {
  outline: 2px solid #a5b4fc;
  outline-offset: -2px;
}
.shell-submenu {
  margin-left: 21px;
  border-left: 1px solid var(--theme-border-chrome, #34465c);
  padding-left: 5px;
}
.shell-submenu .shell-nav-link {
  font-size: calc(12px * var(--taskflow-font-scale, 1)) !important;
}
.shell-nav-divider {
  height: 1px;
  margin: 12px 10px;
  background: #2d4159;
}
.is-collapsed .shell-brand {
  padding: 0 0 24px;
  justify-content: center;
}
.is-collapsed .shell-brand a {
  justify-content: center;
}
.is-collapsed .sidebar-toggle {
  position: absolute;
  right: -23px;
  top: 6px;
  width: 24px;
  height: 26px;
  border: 1px solid var(--theme-border-chrome, #34465c);
  background: #1c3046;
  color: var(--theme-chrome-text, #d9e3f0);
  border-radius: 6px;
  z-index: 1;
}
.is-collapsed nav .shell-nav-link {
  justify-content: center;
  padding-inline: 0;
}
.project-switcher {
  position: relative;
  margin-bottom: 16px;
}
.project-switcher-trigger {
  display: flex;
  align-items: center;
  width: 100%;
  gap: 10px;
  padding: 10px;
  border: 1px solid var(--theme-border-chrome, #34465c);
  border-radius: 8px;
  color: var(--theme-chrome-text, #e2eaf6);
  font-size: calc(12px * var(--taskflow-font-scale, 1));
  cursor: pointer;
}
.project-mark {
  display: grid;
  place-items: center;
  width: 26px;
  height: 26px;
  border-radius: 6px;
  background: #7c66c3;
  color: white;
  flex-shrink: 0;
}
.is-collapsed .project-switcher-trigger {
  padding: 8px;
  justify-content: center;
}
.popover-dismiss {
  position: fixed;
  inset: 0;
  cursor: default;
  z-index: 55;
}
.project-picker {
  position: absolute;
  left: 0;
  top: calc(100% + 7px);
  box-sizing: border-box;
  width: 100%;
  max-width: 100%;
  border: 1px solid var(--theme-border);
  border-radius: 12px;
  background: var(--theme-surface);
  color: var(--theme-text);
  box-shadow: 0 14px 45px #07132326;
  padding: 10px;
  z-index: 60;
}
.project-picker.from-rail {
  left: 56px;
  top: 0;
  width: 335px;
  max-width: calc(100vw - 106px);
}
.picker-caption {
  font-size: calc(10px * var(--taskflow-font-scale, 1));
  font-weight: 700;
  letter-spacing: 1.2px;
  color: var(--theme-muted);
  padding: 14px 8px 5px;
}
.picker-results {
  max-height: min(380px, 55vh);
  overflow-y: auto;
}
.project-option {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 8px;
  width: 100%;
  text-align: left;
  font-size: calc(12px * var(--taskflow-font-scale, 1));
  border-radius: 6px;
  cursor: pointer;
}
.project-option:hover:enabled {
  background: var(--theme-subtle);
}
.project-option:disabled {
  color: var(--theme-muted);
  cursor: not-allowed;
}
.project-option small {
  display: block;
  margin-top: 3px;
  color: var(--theme-muted);
  font-size: calc(10px * var(--taskflow-font-scale, 1));
}
.picker-message {
  font-size: calc(12px * var(--taskflow-font-scale, 1));
  color: var(--theme-muted);
  padding: 12px 8px;
}
.picker-footer {
  display: block;
  padding: 12px 8px 4px;
  border-top: 1px solid var(--theme-border);
  color: var(--theme-accent);
  font-size: calc(12px * var(--taskflow-font-scale, 1));
}
.organization-switcher {
  position: relative;
  padding-top: 12px;
  border-top: 1px solid #2d4159;
}
.organization-switcher > button {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 8px;
  width: 100%;
  border: 1px solid var(--theme-border-chrome, #34465c);
  border-radius: 8px;
  text-align: left;
  font-size: calc(12px * var(--taskflow-font-scale, 1));
  font-weight: 600;
  cursor: pointer;
}
.organization-mark {
  display: grid;
  place-items: center;
  flex-shrink: 0;
  height: 40px;
  width: 40px;
  overflow: hidden;
  background: white;
  border-radius: 50%;
}
.organization-mark img {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: contain;
}
.organization-label {
  min-width: 0;
  flex: 1;
}
.organization-company {
  display: block;
  line-height: 1.4;
  font-size: calc(11px * var(--taskflow-font-scale, 1));
  font-weight: 650;
}
.organization-switcher small {
  display: block;
  color: var(--theme-chrome-muted, #99adc3);
  font-size: calc(10px * var(--taskflow-font-scale, 1));
  margin-top: 3px;
  font-weight: 400;
}
.is-collapsed .organization-switcher > button {
  justify-content: center;
  padding: 8px 0;
}
.organization-popover {
  position: absolute;
  left: 0;
  bottom: 100%;
  width: 255px;
  padding: 18px;
  background: var(--theme-subtle-chrome, #20374f);
  color: white;
  border: 1px solid #3c5473;
  box-shadow: 0 8px 30px #0003;
  border-radius: 10px;
  font-size: calc(13px * var(--taskflow-font-scale, 1));
}
.organization-popover p {
  margin-block: 6px;
}
.shell-search {
  display: flex;
  align-items: center;
  gap: 9px;
  border: 1px solid var(--theme-border);
  background: var(--theme-canvas);
  color: var(--theme-muted);
  border-radius: 7px;
  padding: 9px 12px;
}
.shell-search:focus-within {
  border-color: var(--theme-accent);
  box-shadow: 0 0 0 2px color-mix(in srgb, var(--theme-accent) 10%, transparent);
}
.shell-search svg {
  flex-shrink: 0;
}
.shell-search input {
  width: 100%;
  min-width: 0;
  font-size: calc(12px * var(--taskflow-font-scale, 1));
  background: transparent !important;
  outline: none;
  color: var(--theme-text);
}
.shell-search kbd {
  font-size: calc(11px * var(--taskflow-font-scale, 1));
  border: 1px solid var(--theme-border);
  padding: 0 5px;
  border-radius: 3px;
}
@media (max-width: 700px) {
.app-shell {
    --shell-sidebar-width: 205px;
    grid-template-columns: var(--shell-sidebar-width) minmax(0, 1fr);
  }
.app-shell.sidebar-collapsed {
    --shell-sidebar-width: 76px;
  }
.shell-sidebar {
    padding-inline: 8px !important;
  }
.shell-search kbd {
    display: none;
  }
.shell-search {
    padding: 8px;
  }
}
@media (prefers-reduced-motion: reduce) {
.app-shell {
    transition: none;
  }
}
`;
