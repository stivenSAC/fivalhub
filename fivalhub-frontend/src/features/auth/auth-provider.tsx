"use client";

import * as React from "react";
import { logoutAccount } from "@/services/auth";
import {
  fetchCurrentUser,
  updateCurrentUser,
  type DisplayDensity,
  type PreferredLanguage,
  type ThemeMode,
  type UserMe,
  type UserMeUpdate,
} from "@/services/users";

const STORAGE_THEME_KEY = "fivalhub:theme";
const STORAGE_DENSITY_KEY = "fivalhub:density";
const STORAGE_CURRENCY_KEY = "fivalhub:currency";

export const SUPPORTED_CURRENCIES = ["USD", "EUR", "COP", "MXN"] as const;
export type SupportedCurrency = (typeof SUPPORTED_CURRENCIES)[number];

interface AuthContextValue {
  user: UserMe | null;
  isLoading: boolean;
  themeMode: ThemeMode;
  densityMode: DisplayDensity;
  baseCurrency: string;
  setThemeMode: (mode: ThemeMode) => Promise<void>;
  setDensityMode: (density: DisplayDensity) => Promise<void>;
  setBaseCurrency: (currency: string) => Promise<void>;
  syncLanguage: (language: PreferredLanguage) => Promise<void>;
  refreshUser: () => Promise<UserMe | null>;
  updateMe: (payload: UserMeUpdate) => Promise<UserMe>;
  logout: () => Promise<void>;
}

const AuthContext = React.createContext<AuthContextValue | null>(null);

function applyThemeToDocument(mode: ThemeMode) {
  if (typeof document === "undefined") return;
  const root = document.documentElement;
  const prefersDark =
    typeof window !== "undefined" &&
    window.matchMedia &&
    window.matchMedia("(prefers-color-scheme: dark)").matches;
  const shouldBeDark = mode === "dark" || (mode === "system" && prefersDark);
  root.classList.toggle("dark", shouldBeDark);
}

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = React.useState<UserMe | null>(null);
  const [isLoading, setIsLoading] = React.useState(true);
  const [themeMode, setThemeModeState] = React.useState<ThemeMode>("light");
  const [densityMode, setDensityModeState] = React.useState<DisplayDensity>("essential");
  const [baseCurrency, setBaseCurrencyState] = React.useState<string>("USD");

  React.useEffect(() => {
    const savedTheme = localStorage.getItem(STORAGE_THEME_KEY) as ThemeMode | null;
    const savedDensity = localStorage.getItem(STORAGE_DENSITY_KEY) as DisplayDensity | null;
    const savedCurrency = localStorage.getItem(STORAGE_CURRENCY_KEY);

    if (savedTheme === "light" || savedTheme === "dark" || savedTheme === "system") {
      setThemeModeState(savedTheme);
      applyThemeToDocument(savedTheme);
    } else {
      applyThemeToDocument("light");
    }

    if (savedDensity === "essential" || savedDensity === "pro") {
      setDensityModeState(savedDensity);
    }

    if (savedCurrency && /^[A-Z]{3}$/.test(savedCurrency)) {
      setBaseCurrencyState(savedCurrency);
    }
  }, []);

  React.useEffect(() => {
    applyThemeToDocument(themeMode);
    if (themeMode !== "system" || typeof window === "undefined" || !window.matchMedia) {
      return;
    }
    const mq = window.matchMedia("(prefers-color-scheme: dark)");
    const listener = () => applyThemeToDocument("system");
    mq.addEventListener("change", listener);
    return () => mq.removeEventListener("change", listener);
  }, [themeMode]);

  const applyUserPreferences = React.useCallback((me: UserMe) => {
    if (!me.preference) return;
    if (me.preference.theme_mode) {
      setThemeModeState(me.preference.theme_mode);
      localStorage.setItem(STORAGE_THEME_KEY, me.preference.theme_mode);
    }
    if (me.preference.display_density) {
      setDensityModeState(me.preference.display_density);
      localStorage.setItem(STORAGE_DENSITY_KEY, me.preference.display_density);
    }
    if (me.preference.base_currency) {
      setBaseCurrencyState(me.preference.base_currency);
      localStorage.setItem(STORAGE_CURRENCY_KEY, me.preference.base_currency);
    }
  }, []);

  const refreshUser = React.useCallback(async (): Promise<UserMe | null> => {
    try {
      const me = await fetchCurrentUser();
      setUser(me);
      applyUserPreferences(me);
      return me;
    } catch {
      setUser(null);
      return null;
    } finally {
      setIsLoading(false);
    }
  }, [applyUserPreferences]);

  React.useEffect(() => {
    void refreshUser();
  }, [refreshUser]);

  const updateMe = React.useCallback(
    async (payload: UserMeUpdate): Promise<UserMe> => {
      const updated = await updateCurrentUser(payload);
      setUser(updated);
      applyUserPreferences(updated);
      return updated;
    },
    [applyUserPreferences],
  );

  const setThemeMode = React.useCallback(
    async (mode: ThemeMode) => {
      setThemeModeState(mode);
      localStorage.setItem(STORAGE_THEME_KEY, mode);
      applyThemeToDocument(mode);
      if (user) {
        try {
          const updated = await updateCurrentUser({ theme_mode: mode });
          setUser(updated);
        } catch {
          // Keep local preference even if offline
        }
      }
    },
    [user],
  );

  const setDensityMode = React.useCallback(
    async (density: DisplayDensity) => {
      setDensityModeState(density);
      localStorage.setItem(STORAGE_DENSITY_KEY, density);
      if (user) {
        try {
          const updated = await updateCurrentUser({ display_density: density });
          setUser(updated);
        } catch {
          // Keep local preference even if offline
        }
      }
    },
    [user],
  );

  const setBaseCurrency = React.useCallback(
    async (currency: string) => {
      setBaseCurrencyState(currency);
      localStorage.setItem(STORAGE_CURRENCY_KEY, currency);
      if (user) {
        try {
          const updated = await updateCurrentUser({ base_currency: currency });
          setUser(updated);
        } catch {
          // Keep local preference even if offline
        }
      }
    },
    [user],
  );

  const syncLanguage = React.useCallback(
    async (language: PreferredLanguage) => {
      if (!user) return;
      try {
        const updated = await updateCurrentUser({ preferred_language: language });
        setUser(updated);
      } catch {
        // Ignore network errors during navigation
      }
    },
    [user],
  );

  const logout = React.useCallback(async () => {
    try {
      await logoutAccount();
    } finally {
      setUser(null);
    }
  }, []);

  const value = React.useMemo<AuthContextValue>(
    () => ({
      user,
      isLoading,
      themeMode,
      densityMode,
      baseCurrency,
      setThemeMode,
      setDensityMode,
      setBaseCurrency,
      syncLanguage,
      refreshUser,
      updateMe,
      logout,
    }),
    [
      user,
      isLoading,
      themeMode,
      densityMode,
      baseCurrency,
      setThemeMode,
      setDensityMode,
      setBaseCurrency,
      syncLanguage,
      refreshUser,
      updateMe,
      logout,
    ],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const ctx = React.useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return ctx;
}
