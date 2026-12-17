import { createGlobalStyle } from "styled-components";

export const PageHeaderStyles = createGlobalStyle`
.restricted-search-result small {
  display: block;
  margin-top: 3px;
  color: var(--theme-muted);
  font-size: calc(10px * var(--taskflow-font-scale, 1));
}
.shell-topbar {
  position: sticky;
  top: 0;
  z-index: 40;
  height: var(--shell-header-height);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  padding: 0 28px;
  border: 0;
  background: var(--shell-chrome-background);
  box-shadow: none;
  color: var(--theme-chrome-text, #d9e3f0);
}
.shell-topbar::after {
  content: "";
  position: absolute;
  top: 100%;
  left: 0;
  width: var(--shell-corner-radius);
  height: var(--shell-corner-radius);
  pointer-events: none;
  background: radial-gradient(
    circle at 100% 100%,
    transparent calc(var(--shell-corner-radius) - 0.5px),
    var(--shell-chrome-background) var(--shell-corner-radius)
  );
}
.sidebar-collapsed .shell-topbar {
  padding-left: 28px;
}
.global-search {
  width: min(480px, 100%);
  position: relative;
  min-width: 0;
}
@media (min-width: 1101px) {
.shell-topbar .global-search {
    position: absolute;
    left: calc(50% - var(--shell-sidebar-width) / 2);
    transform: translateX(-50%);
    width: min(480px, calc(100vw - 1080px));
  }
.shell-topbar .topbar-actions {
    margin-left: auto;
  }
}
.shell-topbar .shell-search {
  border-color: var(--theme-border-chrome, #3b526c);
  background: var(--theme-subtle-chrome, #20374f);
  color: var(--theme-chrome-muted, #b9cce0);
}
.shell-topbar .shell-search input {
  color: var(--theme-chrome-text, #f1f6fc);
}
.shell-topbar .shell-search input::placeholder {
  color: var(--theme-chrome-muted, #b9cce0);
  opacity: 1;
}
.shell-topbar .shell-search:focus-within {
  border-color: #a8b9fb;
  box-shadow: 0 0 0 2px #a8b9fb33;
}
.shell-topbar .shell-search kbd {
  border-color: var(--theme-border-chrome, #526a84);
  color: var(--theme-chrome-text, #d9e3f0);
}
.shell-topbar .profile-menu-trigger,
.shell-topbar .topbar-icon {
  color: var(--theme-chrome-text, #d9e3f0);
}
.shell-topbar .profile-menu-trigger {
  background: var(--theme-chrome, #122235);
}
.shell-topbar .profile-menu-trigger:hover,
.shell-topbar .topbar-icon:hover {
  background: var(--theme-subtle-chrome, #243b53);
  color: #fff;
}
.shell-topbar .topbar-divider {
  background: var(--theme-border-chrome, #3b506a);
}
.shell-topbar .profile-menu-name > span:first-child {
  color: var(--theme-chrome-text, #f1f6fc);
}
.shell-topbar .profile-menu-name > span + span {
  color: var(--theme-chrome-muted, #b9cce0);
  background: var(--theme-chrome, #122235);
}
.shell-topbar .profile-menu-trigger .avatar {
  background: var(--theme-subtle-chrome, #344d68);
  color: var(--theme-chrome-text, #f1f6fc);
}
.shell-topbar :is(.global-search-results, .profile-menu-dropdown, .notification-popover) {
  color: var(--theme-text);
}
.global-search-results {
  position: absolute;
  top: calc(100% + 10px);
  left: 0;
  width: 100%;
  max-height: 70vh;
  overflow-y: auto;
  background: var(--theme-surface);
  border: 1px solid var(--theme-border);
  border-radius: 10px;
  padding: 8px;
  box-shadow: 0 16px 35px #101a3020;
}
.global-search-results a,
.restricted-search-result {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  padding: 9px;
  border-radius: 6px;
  font-size: calc(12px * var(--taskflow-font-scale, 1));
}
.global-search-results a:hover {
  background: var(--theme-subtle);
  color: var(--theme-accent);
}
.restricted-search-result {
  color: var(--theme-muted);
}
.topbar-actions {
  display: flex;
  align-items: center;
  gap: 16px;
  flex-shrink: 0;
}
.topbar-actions > .relative {
  max-width: 220px;
}
.profile-menu {
  position: relative;
  min-width: 0;
  max-width: 240px;
}
.profile-menu-trigger {
  display: flex;
  align-items: center;
  gap: 10px;
  width: 100%;
  min-width: 0;
  padding: 5px 8px;
  border-radius: 9px;
  cursor: pointer;
  text-align: left;
}
.profile-menu-trigger:hover {
  background: var(--theme-subtle);
}
.profile-menu-trigger:focus-visible {
  outline: 2px solid var(--theme-focus);
  outline-offset: 2px;
}
.profile-menu-name {
  flex: 1;
  min-width: 0;
}
.profile-menu-dropdown {
  position: absolute;
  top: calc(100% + 10px);
  right: 0;
  z-index: 50;
  width: 256px;
  max-width: calc(100vw - 32px);
  border: 1px solid var(--theme-border);
  border-radius: 12px;
  background: var(--theme-surface);
  padding-block: 8px;
  box-shadow: 0 12px 35px #101a3020;
}
.topbar-divider {
  height: 30px;
  width: 1px;
  background: var(--theme-border);
}
.topbar-icon {
  display: grid;
  place-items: center;
  height: 36px;
  width: 36px;
  border-radius: 50%;
  color: var(--theme-muted);
  cursor: pointer;
}
.topbar-icon:hover {
  background: var(--theme-subtle);
  color: var(--theme-accent);
}
.shell-topbar .topbar-create-task {
  width: 40px;
  height: 40px;
  border: 1px solid #7187a1;
  border-radius: 7px;
  background: var(--theme-chrome-action, #315b96);
  color: #fff;
}
.topbar-create-task:focus-visible {
  outline: 2px solid #a5b4fc;
  outline-offset: 3px;
}
.shell-topbar .topbar-create-task:disabled {
  opacity: 0.45;
  cursor: not-allowed;
}
.notification-menu {
  position: relative;
}
.notification-popover {
  position: absolute;
  top: 48px;
  right: 0;
  width: 290px;
  border: 1px solid var(--theme-border);
  border-radius: 12px;
  background: var(--theme-surface);
  box-shadow: 0 12px 40px #101a3020;
  padding: 20px;
  text-align: center;
}
.notification-popover h2 {
  text-align: left;
  font-size: calc(14px * var(--taskflow-font-scale, 1));
  font-weight: 650;
  margin-bottom: 25px;
}
.notification-popover > svg {
  margin: 0 auto 14px;
  color: var(--theme-muted);
}
.notification-popover b {
  font-size: calc(13px * var(--taskflow-font-scale, 1));
}
.notification-popover p {
  color: var(--theme-muted);
  font-size: calc(12px * var(--taskflow-font-scale, 1));
  margin: 7px 0 20px;
}
.notification-popover a {
  font-size: calc(11px * var(--taskflow-font-scale, 1));
  color: var(--theme-accent);
}
@media (max-width: 1360px) {
.topbar-actions .profile-menu-name {
    display: none;
  }
.shell-topbar {
    padding-inline: 18px;
  }
}
@media (min-width: 1101px) and (max-width: 1360px) {
.shell-topbar .global-search {
    width: min(480px, calc(100vw - 744px));
  }
}
@media (max-width: 700px) {
.shell-topbar {
    padding-inline: 12px;
    gap: 10px;
    height: auto;
    min-height: var(--shell-header-height);
    flex-wrap: wrap;
    padding-block: 12px;
  }
.shell-topbar .global-search {
    order: 1;
    width: 100%;
  }
.topbar-actions {
    margin-left: auto;
    max-width: 100%;
    flex-wrap: wrap;
    justify-content: flex-end;
    gap: 5px;
  }
.sidebar-collapsed .shell-topbar {
    padding-left: 12px;
  }
.topbar-divider {
    display: none;
  }
.shell-topbar .shell-search input {
    font-size: calc(11px * var(--taskflow-font-scale, 1));
  }
.notification-popover {
    right: -50px;
    max-width: calc(100vw - 100px);
  }
.global-search-results {
    width: min(310px, calc(100vw - 100px));
  }
}
.data-environment-badge {
  border: 1px solid #c4b5fd;
  background: #ede9fe;
  color: #5b21b6;
  border-radius: 6px;
  padding: 5px 8px;
  font:
    600 11px/1.2 system-ui,
    sans-serif;
  letter-spacing: 0.08em;
}
`;
