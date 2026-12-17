import { useOrganization } from "../../../organizations/context/OrganizationContext";
import { HeaderSearch } from "./components/HeaderSearch";
import { HeaderCreateTask } from "./components/HeaderCreateTask";
import { HeaderThemeToggle } from "./components/HeaderThemeToggle";
import { HeaderAlerts } from "./components/HeaderAlerts";
import { HeaderUserProfile } from "./components/HeaderUserProfile";
import { PageHeaderStyles } from "./PageHeader.styles";

export function PageHeader() {
  const { environment } = useOrganization();
  return (
    <>
      <PageHeaderStyles />
      <header className="shell-topbar">
        <HeaderSearch />
        <div className="topbar-actions">
          {environment && ["preprod", "test"].includes(environment) && (
            <span className="data-environment-badge" title={`Connected to ${environment} data`}>
              {environment.toUpperCase()}
            </span>
          )}
          <HeaderCreateTask />
          <HeaderThemeToggle />
          <HeaderAlerts />
          <span className="topbar-divider" />
          <HeaderUserProfile />
        </div>
      </header>
    </>
  );
}
