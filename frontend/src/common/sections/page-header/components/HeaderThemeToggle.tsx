import { Moon, Sun } from "lucide-react";
import { useTheme } from "../../../features/settings/hooks/useTheme";
import { useTranslation } from "../../../shared/i18n/hooks/useTranslation";
import { useAppSelector } from "../../../store";

export function HeaderThemeToggle() {
  const { theme, setTheme } = useTheme();
  const { t } = useTranslation();
  const lightTheme = useAppSelector((state) => state.theme.lightTheme);
  return (
    <button
      type="button"
      className="topbar-icon"
      aria-label={t(
        theme === "night" ? "sprintTrain.switchToLightTheme" : "sprintTrain.switchToNightTheme",
      )}
      onClick={() => setTheme(theme === "night" ? lightTheme : "night")}
    >
      {theme === "night" ? <Sun size={20} /> : <Moon size={20} />}
    </button>
  );
}
