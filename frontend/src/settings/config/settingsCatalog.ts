import {
  BarChart3,
  Building2,
  CalendarRange,
  CreditCard,
  FileClock,
  GitBranch,
  LayoutTemplate,
  Plug,
  Settings2,
  ShieldCheck,
  UsersRound,
  UserRound,
  Zap,
  type LucideIcon,
} from "lucide-react";

export interface SettingsCategory {
  id: string;
  title: string;
  description: string;
  icon: LucideIcon;
  color: string;
  items: string[];
}
export const settingSlug = (label: string) =>
  label
    .toLowerCase()
    .replaceAll("&", "and")
    .replaceAll("/", "-")
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-|-$/g, "");

// Keep existing bookmarks working while each setting has one navigation entry.
export const settingsRedirects: Record<string, string> = {
  "administration/users": "/users",
  teams: "/settings/users-teams/teams",
  "project-settings": "/settings/work-management",
  "personal/theme-light-dark": "/settings/personal/preferences",
  "personal/language": "/settings/personal/preferences",
  "work-management/statuses": "/settings/work-management/workflow-designer",
  "agile/board-templates": "/settings/templates/board-templates",
  "agile/sprint-templates": "/settings/templates/sprint-templates",
  "agile/story-points": "/settings/work-management/story-points",
  "project-planning/project-templates": "/settings/templates/project-templates",
};

export const settingsCategories: SettingsCategory[] = [
  {
    id: "organizations",
    title: "Organization Settings",
    description: "Manage your organizations and switch between companies.",
    icon: Building2,
    color: "blue",
    items: ["Organizations"],
  },
  {
    id: "personal",
    title: "Personal Settings",
    description: "Make Taskflow yours. Manage your profile, appearance and preferences.",
    icon: UserRound,
    color: "violet",
    items: [
      "Profile",
      "Preferences",
      "Time Zone",
      "Notifications",
      "Email Preferences",
      "Calendar Preferences",
      "Security",
      "API Tokens",
      "Connected Accounts",
    ],
  },
  {
    id: "administration",
    title: "Administration",
    description: "Manage billing, audit logs, menu configuration and typography.",
    icon: ShieldCheck,
    color: "violet",
    items: ["Billing & Subscription", "Audit Logs", "Configure Taskflow", "Font & Size"],
  },
  {
    id: "users-teams",
    title: "Users & Teams",
    description: "Manage users, teams, roles, permissions and organization access.",
    icon: UsersRound,
    color: "green",
    items: [
      "Users",
      "Groups",
      "Teams",
      "Departments",
      "Roles",
      "Permissions",
      "Access Requests",
      "Guest Users",
    ],
  },
  {
    id: "security",
    title: "Security",
    description: "Manage authentication, policies, sessions and data protection.",
    icon: ShieldCheck,
    color: "blue",
    items: [
      "Password Policy",
      "SSO",
      "MFA",
      "Session Management",
      "IP Restrictions",
      "Audit Logs",
      "Compliance",
      "Data Retention",
    ],
  },
  {
    id: "work-management",
    title: "Work Management",
    description: "Shape task types, workflows, statuses, priorities and estimation.",
    icon: Settings2,
    color: "orange",
    items: [
      "Task Types",
      "Workflow Designer",
      "Transitions",
      "Priorities",
      "Severity Levels",
      "Story Points",
      "Estimation Units",
      "Sprint Rules",
      "Release Rules",
    ],
  },
  {
    id: "agile",
    title: "Agile",
    description: "Set up boards, sprints, delivery standards and team velocity.",
    icon: GitBranch,
    color: "pink",
    items: [
      "Boards",
      "Sprints",
      "Definition of Ready",
      "Definition of Done",
      "Velocity Settings",
      "Burndown Settings",
      "Kanban Limits",
    ],
  },
  {
    id: "project-planning",
    title: "Project Planning",
    description: "Configure WBS, dependencies, CPM/PERT, resources and baselines.",
    icon: CalendarRange,
    color: "violet",
    items: [
      "WBS Settings",
      "Dependency Types",
      "Milestone Types",
      "Resource Types",
      "Calendars",
      "Critical Path Settings",
      "PERT Calculation Settings",
      "Baseline Settings",
    ],
  },
  {
    id: "reports",
    title: "Reports & Analytics",
    description: "Explore delivery insights and configure reporting preferences.",
    icon: BarChart3,
    color: "violet",
    items: ["Reports", "Dashboard Templates", "KPIs", "Report Settings"],
  },
  {
    id: "automation",
    title: "Automation",
    description: "Organize rules, triggers, actions and approval flows.",
    icon: Zap,
    color: "orange",
    items: ["Rules", "Triggers", "Actions", "Approval Flows"],
  },
  {
    id: "integrations",
    title: "Integrations",
    description: "Bring your collaboration, development and business tools together.",
    icon: Plug,
    color: "slate",
    items: [
      "Microsoft Teams",
      "Outlook",
      "Slack",
      "GitHub",
      "GitLab",
      "Bitbucket",
      "Jenkins",
      "Azure DevOps",
      "Google Drive",
      "OneDrive",
      "SharePoint",
      "Power BI",
      "SAP",
    ],
  },
  {
    id: "templates",
    title: "Templates Library",
    description: "Find a starting point for projects, boards, workflows and reports.",
    icon: LayoutTemplate,
    color: "slate",
    items: [
      "Project Templates",
      "Board Templates",
      "Sprint Templates",
      "Workflow Templates",
      "Report Templates",
      "Checklist Templates",
      "Risk Templates",
    ],
  },
];

export const administrationSections: SettingsCategory[] = [
  {
    id: "billing-and-subscription",
    title: "Billing & Subscription",
    description: "Your organization plan, billing information and usage.",
    icon: CreditCard,
    color: "blue",
    items: ["Plan Details", "Billing Details", "Invoices", "Usage"],
  },
  {
    id: "audit-logs",
    title: "Audit Logs",
    description: "Review organization activity and administrative changes.",
    icon: FileClock,
    color: "green",
    items: ["Activity Log", "Administrative Changes", "Exports"],
  },
];
