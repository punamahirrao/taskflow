import { css } from "styled-components";

/** Additional light themes share semantic tokens across all frontend pages. */
export const ColorThemeStyles = css`
  html[data-theme="blue"] {
    --theme-canvas: #eaf4fa;
    --theme-surface: #ffffff;
    --theme-subtle: #dfeef7;
    --theme-border: #cadde9;
    --theme-text: #172f42;
    --theme-muted: #526e80;
    --theme-accent: #245fc1;
    --theme-accent-hover: #194a9d;
    --theme-focus: #245fc1;
    --theme-chrome: #cddfe9;
    --theme-chrome-text: #203c51;
    --theme-chrome-muted: #4d687b;
    --theme-nav-active: #ffb5a7;
    --theme-nav-active-text: #512c30;
    --theme-hero-start: #102e70;
    --theme-hero-end: #1563ce;
    --theme-hero-glow: #3589df;
    --theme-hero-ring: #ffb7a8;
    --theme-chart-added: #e68d7c;
    --theme-chart-finished: #2b70bd;
    color-scheme: light;
  }
  html[data-theme="amber"] {
    --theme-canvas: #faf5e9;
    --theme-surface: #fffdf7;
    --theme-subtle: #f1e9d5;
    --theme-border: #ded7c6;
    --theme-text: #372e22;
    --theme-muted: #72644e;
    --theme-accent: #a85b08;
    --theme-accent-hover: #874505;
    --theme-focus: #a85b08;
    --theme-chrome: #dfdbce;
    --theme-chrome-text: #3e382d;
    --theme-chrome-muted: #6e6556;
    --theme-nav-active: #ffd784;
    --theme-nav-active-text: #51360d;
    --theme-hero-start: #a6360c;
    --theme-hero-end: #c0780d;
    --theme-hero-glow: #da9b29;
    --theme-hero-ring: #ffda83;
    --theme-chart-added: #e0b240;
    --theme-chart-finished: #af741a;
    color-scheme: light;
  }
  html[data-theme="green"] {
    --theme-canvas: #eaf7ef;
    --theme-surface: #f7fff9;
    --theme-subtle: #d9eee1;
    --theme-border: #c6dfcf;
    --theme-text: #173c2e;
    --theme-muted: #4d6e5c;
    --theme-accent: #16634d;
    --theme-accent-hover: #104d3c;
    --theme-focus: #16634d;
    --theme-chrome: #c6d9cb;
    --theme-chrome-text: #234336;
    --theme-chrome-muted: #4e6a59;
    --theme-nav-active: #b4ebc9;
    --theme-nav-active-text: #1a5135;
    --theme-hero-start: #103c30;
    --theme-hero-end: #117753;
    --theme-hero-glow: #299777;
    --theme-hero-ring: #a0e8cf;
    --theme-chart-added: #6eac88;
    --theme-chart-finished: #28795c;
    color-scheme: light;
  }
  html[data-theme="purple"] {
    --theme-canvas: #f2edf7;
    --theme-surface: #fdfaff;
    --theme-subtle: #e8dff0;
    --theme-border: #d9cee4;
    --theme-text: #38243f;
    --theme-muted: #74617b;
    --theme-accent: #783d83;
    --theme-accent-hover: #602d69;
    --theme-focus: #783d83;
    --theme-chrome: #d7cfdf;
    --theme-chrome-text: #413048;
    --theme-chrome-muted: #705d79;
    --theme-nav-active: #e7b8d0;
    --theme-nav-active-text: #5b2b46;
    --theme-hero-start: #3e1d43;
    --theme-hero-end: #73305f;
    --theme-hero-glow: #b15b8d;
    --theme-hero-ring: #e7a1ca;
    --theme-chart-added: #b58bbd;
    --theme-chart-finished: #87529e;
    color-scheme: light;
  }
  html:is([data-theme="blue"], [data-theme="amber"], [data-theme="green"], [data-theme="purple"]) {
    --project-card-border: var(--theme-border);
    --theme-delivery-link: var(--theme-accent);
    --theme-subtle-chrome: color-mix(in srgb, var(--theme-chrome) 72%, white);
    --theme-border-chrome: color-mix(in srgb, var(--theme-chrome-text) 24%, var(--theme-chrome));
    --theme-chrome-action: var(--theme-accent);
    --theme-hero-muted: #f6f4f9;
    --theme-hero-track: rgb(255 255 255 / 24%);
    --project-card-surface: var(--theme-surface);
    --project-card-focus: var(--theme-focus);
    --project-card-avatar-background: var(--theme-subtle);
    --project-card-avatar-text: var(--theme-accent);
    --project-card-muted-text: var(--theme-muted);
    --project-card-progress-track: var(--theme-subtle);
    --project-card-progress-fill: var(--theme-accent);
    --project-card-default-background: var(--theme-subtle);
    --project-card-default-text: var(--theme-accent);
    --project-dialog-border: var(--theme-border);
    --project-dialog-title: var(--theme-text);
    --project-dialog-label: var(--theme-text);
    --project-dialog-input-border: var(--theme-border);
    --project-dialog-input-background: var(--theme-surface);
    --project-dialog-close-text: var(--theme-muted);
    --project-dialog-close-hover-background: var(--theme-subtle);
    --project-dialog-cancel-background: var(--theme-subtle);
    --project-dialog-cancel-hover-background: var(--theme-border);
    --project-dialog-cancel-text: var(--theme-text);
    --project-dialog-submit-background: var(--theme-accent);
    --project-dialog-submit-hover-background: var(--theme-accent-hover);
    --auth-field-background: var(--theme-subtle);
    --auth-field-border: var(--theme-border);
    --auth-field-text: var(--theme-text);
    --auth-label-text: var(--theme-text);
    --auth-muted-text: var(--theme-muted);
    --auth-accent: var(--theme-accent);
    --auth-accent-hover: var(--theme-accent-hover);
    --auth-accent-border: var(--theme-border);
    --auth-accent-soft: var(--theme-subtle);
    --auth-focus: var(--theme-focus);
    --profile-field-background: var(--theme-surface);
    --profile-field-border: var(--theme-border);
    --profile-field-text: var(--theme-text);
    --profile-field-muted: var(--theme-muted);
    --profile-field-label: var(--theme-text);
    --profile-focus: var(--theme-focus);
    --profile-focus-ring: var(--theme-subtle);
    --profile-accent: var(--theme-accent);
    --profile-divider: var(--theme-border);
  }
  html:is([data-theme="blue"], [data-theme="amber"], [data-theme="green"], [data-theme="purple"])
    body,
  html:is([data-theme="blue"], [data-theme="amber"], [data-theme="green"], [data-theme="purple"])
    main {
    background-color: var(--theme-canvas);
    color: var(--theme-text);
  }
  html:is([data-theme="blue"], [data-theme="amber"], [data-theme="green"], [data-theme="purple"])
    [class*="bg-white"],
  html:is([data-theme="blue"], [data-theme="amber"], [data-theme="green"], [data-theme="purple"])
    [class*="bg-gray-50"],
  html:is([data-theme="blue"], [data-theme="amber"], [data-theme="green"], [data-theme="purple"])
    [class*="bg-slate-50"] {
    background-color: var(--theme-surface) !important;
  }
  html:is([data-theme="blue"], [data-theme="amber"], [data-theme="green"], [data-theme="purple"])
    [class*="bg-gray-100"],
  html:is([data-theme="blue"], [data-theme="amber"], [data-theme="green"], [data-theme="purple"])
    [class*="bg-slate-100"],
  html:is([data-theme="blue"], [data-theme="amber"], [data-theme="green"], [data-theme="purple"])
    [class*="bg-indigo-50"],
  html:is([data-theme="blue"], [data-theme="amber"], [data-theme="green"], [data-theme="purple"])
    [class*="bg-indigo-100"],
  html:is([data-theme="blue"], [data-theme="amber"], [data-theme="green"], [data-theme="purple"])
    [class*="bg-purple-50"] {
    background-color: var(--theme-subtle) !important;
  }
  html:is([data-theme="blue"], [data-theme="amber"], [data-theme="green"], [data-theme="purple"])
    [class*="text-gray-900"],
  html:is([data-theme="blue"], [data-theme="amber"], [data-theme="green"], [data-theme="purple"])
    [class*="text-gray-800"],
  html:is([data-theme="blue"], [data-theme="amber"], [data-theme="green"], [data-theme="purple"])
    [class*="text-slate-900"],
  html:is([data-theme="blue"], [data-theme="amber"], [data-theme="green"], [data-theme="purple"])
    [class*="text-slate-800"] {
    color: var(--theme-text) !important;
  }
  html:is([data-theme="blue"], [data-theme="amber"], [data-theme="green"], [data-theme="purple"])
    [class*="text-gray-500"],
  html:is([data-theme="blue"], [data-theme="amber"], [data-theme="green"], [data-theme="purple"])
    [class*="text-gray-600"],
  html:is([data-theme="blue"], [data-theme="amber"], [data-theme="green"], [data-theme="purple"])
    [class*="text-slate-500"],
  html:is([data-theme="blue"], [data-theme="amber"], [data-theme="green"], [data-theme="purple"])
    [class*="text-slate-600"] {
    color: var(--theme-muted) !important;
  }
  html:is([data-theme="blue"], [data-theme="amber"], [data-theme="green"], [data-theme="purple"])
    [class*="text-indigo-"],
  html:is([data-theme="blue"], [data-theme="amber"], [data-theme="green"], [data-theme="purple"])
    [class*="text-violet-"],
  html:is([data-theme="blue"], [data-theme="amber"], [data-theme="green"], [data-theme="purple"])
    [class*="text-purple-"] {
    color: var(--theme-accent) !important;
  }
  html:is([data-theme="blue"], [data-theme="amber"], [data-theme="green"], [data-theme="purple"])
    [class*="border-gray-"],
  html:is([data-theme="blue"], [data-theme="amber"], [data-theme="green"], [data-theme="purple"])
    [class*="border-slate-"],
  html:is([data-theme="blue"], [data-theme="amber"], [data-theme="green"], [data-theme="purple"])
    [class*="border-indigo-"] {
    border-color: var(--theme-border) !important;
  }
  html:is([data-theme="blue"], [data-theme="amber"], [data-theme="green"], [data-theme="purple"])
    [class*="bg-indigo-600"],
  html:is([data-theme="blue"], [data-theme="amber"], [data-theme="green"], [data-theme="purple"])
    [class*="bg-purple-600"],
  html:is([data-theme="blue"], [data-theme="amber"], [data-theme="green"], [data-theme="purple"])
    [class*="bg-violet-600"] {
    background-color: var(--theme-accent) !important;
  }
`;
