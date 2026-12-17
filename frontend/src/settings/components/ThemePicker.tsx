import { BriefcaseBusiness, Check, Moon, Palette, Sun } from "lucide-react";
import type { ThemeName, ThemeOption } from "../../common/entities/theme";
import { THEME_OPTIONS } from "../../common/entities/theme";
import { useTranslation } from "../../common/shared/i18n/hooks/useTranslation";

const ICONS = {
  original: Sun,
  professional: BriefcaseBusiness,
  night: Moon,
  blue: Palette,
  amber: Palette,
  green: Palette,
  purple: Palette,
};

interface ThemePickerProps {
  selected: ThemeName;
  onSelect: (theme: ThemeName) => void;
}

export function ThemePicker({ selected, onSelect }: ThemePickerProps) {
  const { t } = useTranslation();
  return (
    <fieldset>
      <legend className="text-sm font-semibold text-slate-800">{t("settings.chooseTheme")}</legend>
      <p className="mt-1 text-xs text-slate-500">{t("settings.themeDescription")}</p>
      <div className="mt-4 grid gap-3 lg:grid-cols-3">
        {THEME_OPTIONS.map((option) => (
          <ThemeCard
            key={option.id}
            option={option}
            selected={selected === option.id}
            onSelect={() => onSelect(option.id)}
          />
        ))}
      </div>
    </fieldset>
  );
}

interface ThemeCardProps {
  option: ThemeOption;
  selected: boolean;
  onSelect: () => void;
}

function ThemeCard({ option, selected, onSelect }: ThemeCardProps) {
  const { t } = useTranslation();
  const Icon = ICONS[option.id];
  const themeKey = `theme.${option.id}` as const;
  const descriptionKey = `theme.${option.id}Description` as const;
  return (
    <button
      type="button"
      aria-pressed={selected}
      onClick={onSelect}
      className={`rounded-2xl border p-4 text-left transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-400 ${selected ? "border-indigo-400 bg-indigo-50/60 shadow-sm" : "border-slate-200 bg-white hover:border-indigo-200 hover:bg-slate-50"}`}
    >
      <div className="flex items-start justify-between">
        <span className="flex items-center gap-2 text-sm font-semibold text-slate-800">
          <Icon size={16} className="text-indigo-600" />
          {t(themeKey)}
        </span>
        {selected && <Check size={17} className="text-indigo-600" />}
      </div>
      <p className="mt-2 min-h-9 text-xs leading-5 text-slate-500">{t(descriptionKey)}</p>
      <div className="mt-4 flex overflow-hidden rounded-lg border border-black/5">
        {option.palette.map((color, index) => (
          <span
            key={`${color}-${index}`}
            aria-hidden="true"
            className="theme-swatch h-12 flex-1"
            style={{ "--swatch": color } as import("react").CSSProperties}
          />
        ))}
      </div>
    </button>
  );
}
