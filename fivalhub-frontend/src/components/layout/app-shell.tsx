"use client";

import * as React from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import {
  BarChart3,
  Bell,
  Briefcase,
  Building2,
  Calculator,
  CalendarDays,
  ChevronLeft,
  ChevronRight,
  GitCompareArrows,
  Globe,
  GraduationCap,
  Home,
  LayoutDashboard,
  LogIn,
  LogOut,
  Monitor,
  Moon,
  Newspaper,
  SlidersHorizontal,
  Sun,
  UserPlus,
  Wallet,
} from "lucide-react";
import { CommandSearch } from "@/components/navigation/command-search";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { SUPPORTED_CURRENCIES, useAuth } from "@/features/auth/auth-provider";
import type { Dictionary, Locale } from "@/i18n/config";
import type { ThemeMode } from "@/services/users";
import { cn } from "@/lib/utils";

interface AppShellProps {
  locale: Locale;
  dict: Dictionary;
  children: React.ReactNode;
}

const THEME_CYCLE: ThemeMode[] = ["light", "dark", "system"];

export function AppShell({ locale, dict, children }: AppShellProps) {
  const pathname = usePathname();
  const router = useRouter();
  const {
    user,
    themeMode,
    densityMode,
    baseCurrency,
    setThemeMode,
    setDensityMode,
    setBaseCurrency,
    syncLanguage,
    logout,
  } = useAuth();

  const [collapsed, setCollapsed] = React.useState(false);

  const otherLocale: Locale = locale === "es" ? "en" : "es";

  const handleLocaleSwitch = async () => {
    await syncLanguage(otherLocale);
    const segments = pathname.split("/");
    if (segments[1] === "es" || segments[1] === "en") {
      segments[1] = otherLocale;
      router.push(segments.join("/") || `/${otherLocale}`);
    } else {
      router.push(`/${otherLocale}`);
    }
  };

  const handleThemeCycle = () => {
    const idx = THEME_CYCLE.indexOf(themeMode);
    const next = THEME_CYCLE[(idx + 1) % THEME_CYCLE.length] ?? "light";
    void setThemeMode(next);
  };

  const handleLogout = async () => {
    await logout();
    router.push(`/${locale}/login`);
  };

  const navExplore = [
    { href: `/${locale}`, label: dict.nav.home, icon: Home, exact: true },
    { href: `/${locale}/markets`, label: dict.nav.markets, icon: BarChart3, exact: false },
    { href: `/${locale}/compare`, label: dict.nav.compare, icon: GitCompareArrows, exact: false },
    { href: `/${locale}/calculators`, label: dict.nav.calculators, icon: Calculator, exact: false },
    { href: `/${locale}/economy`, label: dict.nav.economy, icon: Globe, exact: false },
    { href: `/${locale}/news`, label: dict.nav.news, icon: Newspaper, exact: false },
    { href: `/${locale}/calendar`, label: dict.nav.calendar, icon: CalendarDays, exact: false },
    { href: `/${locale}/brokers`, label: dict.nav.brokers, icon: Building2, exact: false },
    { href: `/${locale}/academy`, label: dict.nav.academy, icon: GraduationCap, exact: false },
  ];

  const navSpace = [
    { href: `/${locale}/dashboard`, label: dict.nav.dashboard, icon: LayoutDashboard, exact: false },
    { href: `/${locale}/portfolios`, label: dict.nav.portfolios, icon: Briefcase, exact: false },
    { href: `/${locale}/finance`, label: dict.nav.finance, icon: Wallet, exact: false },
    { href: `/${locale}/alerts`, label: dict.nav.alerts, icon: Bell, exact: false },
  ];

  const isActive = (href: string, exact: boolean) => {
    if (exact) return pathname === href || pathname === `${href}/`;
    return pathname.startsWith(href);
  };

  const ThemeIcon = themeMode === "dark" ? Moon : themeMode === "system" ? Monitor : Sun;
  const themeLabel =
    themeMode === "dark"
      ? dict.header.themeDark
      : themeMode === "system"
        ? dict.header.themeSystem
        : dict.header.themeLight;

  return (
    <div className="min-h-screen flex bg-[var(--background)] text-[var(--foreground)]">
      {/* Desktop Sidebar */}
      <aside
        className={cn(
          "hidden lg:flex flex-col border-r border-[var(--border)] bg-[var(--surface)] transition-[width] duration-150 shrink-0",
          collapsed ? "w-[68px]" : "w-[240px]",
        )}
      >
        <div className="h-14 px-4 flex items-center justify-between border-b border-[var(--border)]">
          <Link
            href={`/${locale}`}
            className="flex items-center gap-2 font-bold tracking-tight text-[var(--primary)] truncate"
          >
            <span className="inline-flex h-7 w-7 shrink-0 items-center justify-center rounded-[6px] bg-[var(--primary)] text-xs font-bold text-[var(--primary-foreground)]">
              FH
            </span>
            {!collapsed && <span className="text-base">{dict.brand.name}</span>}
          </Link>
          <Button
            variant="ghost"
            size="icon"
            onClick={() => setCollapsed((prev) => !prev)}
            aria-label={collapsed ? dict.nav.expand : dict.nav.collapse}
            className="h-7 w-7"
          >
            {collapsed ? <ChevronRight className="h-4 w-4" /> : <ChevronLeft className="h-4 w-4" />}
          </Button>
        </div>

        <nav className="flex-1 p-3 space-y-5 overflow-y-auto">
          <div>
            {!collapsed && (
              <p className="px-2 pb-1.5 text-[11px] font-semibold uppercase tracking-wider text-[var(--muted-foreground)]">
                {dict.nav.groups.explore}
              </p>
            )}
            <ul className="space-y-1">
              {navExplore.map((item) => {
                const Icon = item.icon;
                const active = isActive(item.href, item.exact);
                return (
                  <li key={item.href}>
                    <Link
                      href={item.href}
                      className={cn(
                        "flex items-center gap-2.5 rounded-[6px] px-2.5 py-2 text-sm font-medium transition-colors",
                        active
                          ? "bg-[var(--surface-muted)] text-[var(--primary)]"
                          : "text-[var(--muted-foreground)] hover:bg-[var(--surface-muted)] hover:text-[var(--foreground)]",
                      )}
                    >
                      <Icon className="h-4 w-4 shrink-0" />
                      {!collapsed && <span className="truncate">{item.label}</span>}
                    </Link>
                  </li>
                );
              })}
            </ul>
          </div>

          <div>
            {!collapsed && (
              <p className="px-2 pb-1.5 text-[11px] font-semibold uppercase tracking-wider text-[var(--muted-foreground)]">
                {dict.nav.groups.mySpace}
              </p>
            )}
            <ul className="space-y-1">
              {navSpace.map((item) => {
                const Icon = item.icon;
                const active = isActive(item.href, item.exact);
                return (
                  <li key={item.href}>
                    <Link
                      href={item.href}
                      className={cn(
                        "flex items-center gap-2.5 rounded-[6px] px-2.5 py-2 text-sm font-medium transition-colors",
                        active
                          ? "bg-[var(--surface-muted)] text-[var(--primary)]"
                          : "text-[var(--muted-foreground)] hover:bg-[var(--surface-muted)] hover:text-[var(--foreground)]",
                      )}
                    >
                      <Icon className="h-4 w-4 shrink-0" />
                      {!collapsed && <span className="truncate">{item.label}</span>}
                    </Link>
                  </li>
                );
              })}
            </ul>
          </div>

          <div>
            {!collapsed && (
              <p className="px-2 pb-1.5 text-[11px] font-semibold uppercase tracking-wider text-[var(--muted-foreground)]">
                {dict.nav.groups.account}
              </p>
            )}
            <ul className="space-y-1">
              {user ? (
                <li>
                  <button
                    type="button"
                    onClick={handleLogout}
                    className="w-full flex items-center gap-2.5 rounded-[6px] px-2.5 py-2 text-sm font-medium text-[var(--muted-foreground)] hover:bg-[var(--surface-muted)] hover:text-[var(--foreground)] cursor-pointer"
                  >
                    <LogOut className="h-4 w-4 shrink-0" />
                    {!collapsed && <span className="truncate">{dict.nav.logout}</span>}
                  </button>
                </li>
              ) : (
                <>
                  <li>
                    <Link
                      href={`/${locale}/login`}
                      className={cn(
                        "flex items-center gap-2.5 rounded-[6px] px-2.5 py-2 text-sm font-medium transition-colors",
                        isActive(`/${locale}/login`, false)
                          ? "bg-[var(--surface-muted)] text-[var(--primary)]"
                          : "text-[var(--muted-foreground)] hover:bg-[var(--surface-muted)] hover:text-[var(--foreground)]",
                      )}
                    >
                      <LogIn className="h-4 w-4 shrink-0" />
                      {!collapsed && <span className="truncate">{dict.nav.login}</span>}
                    </Link>
                  </li>
                  <li>
                    <Link
                      href={`/${locale}/register`}
                      className={cn(
                        "flex items-center gap-2.5 rounded-[6px] px-2.5 py-2 text-sm font-medium transition-colors",
                        isActive(`/${locale}/register`, false)
                          ? "bg-[var(--surface-muted)] text-[var(--primary)]"
                          : "text-[var(--muted-foreground)] hover:bg-[var(--surface-muted)] hover:text-[var(--foreground)]",
                      )}
                    >
                      <UserPlus className="h-4 w-4 shrink-0" />
                      {!collapsed && <span className="truncate">{dict.nav.register}</span>}
                    </Link>
                  </li>
                </>
              )}
            </ul>
          </div>
        </nav>
      </aside>

      {/* Main Column */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Sticky Top Header (56px) */}
        <header className="sticky top-0 z-30 h-14 border-b border-[var(--border)] bg-[var(--surface)]/95 backdrop-blur px-4 lg:px-6 flex items-center justify-between gap-3">
          <div className="flex items-center gap-3 min-w-0">
            <Link
              href={`/${locale}`}
              className="lg:hidden flex items-center gap-2 font-bold text-[var(--primary)] shrink-0"
            >
              <span className="inline-flex h-7 w-7 items-center justify-center rounded-[6px] bg-[var(--primary)] text-xs font-bold text-[var(--primary-foreground)]">
                FH
              </span>
              <span className="text-sm">{dict.brand.name}</span>
            </Link>

            <CommandSearch locale={locale} dict={dict} />
          </div>

          {/* Global Controls */}
          <div className="flex items-center gap-1.5 sm:gap-2">
            {/* Density Toggle: Essential / Pro */}
            <div
              className="inline-flex items-center rounded-[6px] border border-[var(--border)] bg-[var(--background)] p-0.5"
              role="group"
              aria-label={dict.header.densityLabel}
            >
              <button
                type="button"
                onClick={() => void setDensityMode("essential")}
                className={cn(
                  "px-2 py-1 text-xs font-medium rounded-[4px] transition-colors cursor-pointer",
                  densityMode === "essential"
                    ? "bg-[var(--primary)] text-[var(--primary-foreground)]"
                    : "text-[var(--muted-foreground)] hover:text-[var(--foreground)]",
                )}
              >
                {dict.header.densityEssential}
              </button>
              <button
                type="button"
                onClick={() => void setDensityMode("pro")}
                className={cn(
                  "px-2 py-1 text-xs font-medium rounded-[4px] transition-colors cursor-pointer inline-flex items-center gap-1",
                  densityMode === "pro"
                    ? "bg-[var(--primary)] text-[var(--primary-foreground)]"
                    : "text-[var(--muted-foreground)] hover:text-[var(--foreground)]",
                )}
              >
                <SlidersHorizontal className="h-3 w-3" />
                {dict.header.densityPro}
              </button>
            </div>

            {/* Currency Selector */}
            <select
              aria-label={dict.header.currencyLabel}
              value={baseCurrency}
              onChange={(e) => void setBaseCurrency(e.target.value)}
              className="hidden sm:inline-flex h-8 rounded-[6px] border border-[var(--border)] bg-[var(--surface)] px-2 text-xs font-medium text-[var(--foreground)] tabular-nums focus:outline-none focus:ring-2 focus:ring-[var(--primary)] cursor-pointer"
            >
              {SUPPORTED_CURRENCIES.map((cur) => (
                <option key={cur} value={cur}>
                  {cur}
                </option>
              ))}
            </select>

            {/* Language Switcher */}
            <Button
              variant="outline"
              size="sm"
              onClick={() => void handleLocaleSwitch()}
              aria-label={dict.header.languageLabel}
              className="h-8 px-2.5 text-xs uppercase font-semibold"
            >
              {locale}
            </Button>

            {/* Theme Toggle */}
            <Button
              variant="outline"
              size="sm"
              onClick={handleThemeCycle}
              aria-label={`${dict.header.themeLabel}: ${themeLabel}`}
              title={`${dict.header.themeLabel}: ${themeLabel}`}
              className="h-8 px-2"
            >
              <ThemeIcon className="h-3.5 w-3.5" />
              <span className="hidden xl:inline text-xs">{themeLabel}</span>
            </Button>

            {/* User status */}
            {user ? (
              <Link href={`/${locale}/dashboard`} className="hidden sm:inline-flex">
                <Badge variant="secondary" className="h-8 px-2.5 text-xs">
                  {user.first_name || user.email}
                </Badge>
              </Link>
            ) : (
              <Button asChild size="sm" className="hidden sm:inline-flex h-8">
                <Link href={`/${locale}/login`}>{dict.nav.login}</Link>
              </Button>
            )}
          </div>
        </header>

        {/* Main Content Area */}
        <main className="flex-1 mx-auto w-full max-w-7xl px-4 lg:px-6 py-6 pb-20 lg:pb-8">
          {children}
        </main>
      </div>

      {/* Mobile Bottom Navigation (< 768px / < lg) */}
      <nav className="lg:hidden fixed bottom-0 inset-x-0 z-30 h-14 border-t border-[var(--border)] bg-[var(--surface)] grid grid-cols-4">
        <Link
          href={`/${locale}`}
          className={cn(
            "flex flex-col items-center justify-center gap-0.5 text-[11px] font-medium",
            isActive(`/${locale}`, true)
              ? "text-[var(--primary)]"
              : "text-[var(--muted-foreground)]",
          )}
        >
          <Home className="h-4 w-4" />
          <span>{dict.nav.home}</span>
        </Link>
        <Link
          href={`/${locale}/markets`}
          className={cn(
            "flex flex-col items-center justify-center gap-0.5 text-[11px] font-medium",
            isActive(`/${locale}/markets`, false)
              ? "text-[var(--primary)]"
              : "text-[var(--muted-foreground)]",
          )}
        >
          <BarChart3 className="h-4 w-4" />
          <span>{dict.nav.markets}</span>
        </Link>
        <Link
          href={`/${locale}/dashboard`}
          className={cn(
            "flex flex-col items-center justify-center gap-0.5 text-[11px] font-medium",
            isActive(`/${locale}/dashboard`, false)
              ? "text-[var(--primary)]"
              : "text-[var(--muted-foreground)]",
          )}
        >
          <LayoutDashboard className="h-4 w-4" />
          <span>{dict.nav.dashboard}</span>
        </Link>
        <Link
          href={user ? `/${locale}/dashboard` : `/${locale}/login`}
          className={cn(
            "flex flex-col items-center justify-center gap-0.5 text-[11px] font-medium",
            isActive(`/${locale}/login`, false)
              ? "text-[var(--primary)]"
              : "text-[var(--muted-foreground)]",
          )}
        >
          <LogIn className="h-4 w-4" />
          <span>{user ? dict.nav.groups.account : dict.nav.login}</span>
        </Link>
      </nav>
    </div>
  );
}
