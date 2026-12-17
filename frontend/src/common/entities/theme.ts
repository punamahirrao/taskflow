export type ThemeName =
  "original" | "professional" | "night" | "blue" | "amber" | "green" | "purple";

export interface ThemeOption {
  id: ThemeName;
  name: string;
  description: string;
  palette: string[];
}

export interface ThemeContextValue {
  theme: ThemeName;
  setTheme: (theme: ThemeName) => void;
}

/** Theme swatches mirror the tokens in App.styles.ts and ColorThemes.styles.ts. */
export const THEME_PALETTES: Record<ThemeName, string[]> = {
  original: ["#f7f7fb", "#ffffff", "#7c3aed", "#1e293b"],
  professional: ["#f6f8fc", "#ffffff", "#2563eb", "#202939"],
  night: ["#090d16", "#121829", "#4f46e5", "#122235", "#10b981", "#f59e0b"],
  blue: ["#eaf4fa", "#ffffff", "#cddfe9", "#245fc1"],
  amber: ["#faf5e9", "#fffdf7", "#dfdbce", "#a85b08"],
  green: ["#eaf7ef", "#f7fff9", "#c6d9cb", "#16634d"],
  purple: ["#f2edf7", "#fdfaff", "#d7cfdf", "#783d83"],
};

export const THEME_OPTIONS: ThemeOption[] = [
  ...(["blue", "amber", "green", "purple"] as const).map((id) => ({
    id,
    name: id.charAt(0).toUpperCase() + id.slice(1),
    description: {
      blue: "Sky blue surfaces with a deep blue delivery banner.",
      amber: "Warm cream surfaces with an amber delivery banner.",
      green: "Mint surfaces with a forest green delivery banner.",
      purple: "Lavender surfaces with a plum delivery banner.",
    }[id],
    palette: THEME_PALETTES[id],
  })),
  {
    id: "original",
    name: "Original",
    description: "The current TaskFlow colors and contrast.",
    palette: THEME_PALETTES.original,
  },
  {
    id: "professional",
    name: "Professional",
    description:
      "A polished light interface with quiet slate surfaces and focused business blue accents.",
    palette: THEME_PALETTES.professional,
  },
  {
    id: "night",
    name: "Night",
    description: "Deep navy canvas, dark navigation, indigo actions, and clear status colors.",
    palette: THEME_PALETTES.night,
  },
];
