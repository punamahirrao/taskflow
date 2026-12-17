import { createSlice, type PayloadAction } from "@reduxjs/toolkit";
import { THEME_OPTIONS, type ThemeName } from "../entities/theme";

const KEY = "taskflow_theme";
const valid = THEME_OPTIONS.map((option) => option.id);
function storedTheme(): ThemeName {
  try {
    const value = localStorage.getItem(KEY);
    const migrated = value === "visual-studio" ? "professional" : value;
    return valid.includes(migrated as ThemeName) ? (migrated as ThemeName) : "original";
  } catch {
    return "original";
  }
}

function storedLightTheme(): ThemeName {
  const current = storedTheme();
  if (current !== "night") return current;
  try {
    const saved = localStorage.getItem("taskflow_light_theme");
    if (saved !== "night" && valid.includes(saved as ThemeName)) return saved as ThemeName;
  } catch {
    /* Use the default light theme when storage is unavailable. */
  }
  return "professional";
}
const themeSlice = createSlice({
  name: "theme",
  initialState: { current: storedTheme(), lightTheme: storedLightTheme() },
  reducers: {
    themeChanged(state, action: PayloadAction<ThemeName>) {
      state.current = action.payload;
      if (action.payload !== "night") state.lightTheme = action.payload;
      try {
        localStorage.setItem(KEY, action.payload);
        localStorage.setItem("taskflow_light_theme", state.lightTheme);
      } catch {
        /* theme remains active for this page */
      }
    },
  },
});
export const themeActions = themeSlice.actions;
export default themeSlice.reducer;
