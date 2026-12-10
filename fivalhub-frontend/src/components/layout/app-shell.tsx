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
  ChevronDown,
  GitCompareArrows,
  Globe,
  GraduationCap,
  LayoutDashboard,
  LogIn,
  LogOut,
  Menu,
  Monitor,
  Moon,
  Newspaper,
  SlidersHorizontal,
  Sun,
  UserPlus,
  Wallet,
  X,
} from "lucide-react";
import { CommandSearch } from "@/components/navigation/command-search";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { SUPPORTED_CURRENCIES, useAuth } from "@/features/auth/auth-provider";
import type { Dictionary, Locale } from "@/i18n/config";
import { cn } from "@/lib/utils";
import type { ThemeMode } from "@/services/users";

interface AppShellProps {
  locale: Locale;
  dict: Dictionary;
  children: React.ReactNode;
}

interface NavSubItem {
  href: string;
  label: string;
  description: string;
  icon: React.ComponentType<{ className?: string }>;
}

interface NavSection {
  id: string;
  label: string;
  items: NavSubItem[];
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

  const [openSection, setOpenSection] = React.useState<string | null>(null);
  const [mobileMenuOpen, setMobileMenuOpen] = React.useState(false);
  const navRef = React.useRef<HTMLElement | null>(null);

  const otherLocale: Locale = locale === "es" ? "en" : "es";

  const sections: NavSection[] = React.useMemo(
    () => [
      {
        id: "markets",
        label: dict.nav.sections.markets,
        items: [
          {
            href: `/${locale}/markets`,
            label: dict.nav.markets,
            description: dict.nav.descriptions.markets,
            icon: BarChart3,
          },
          {
            href: `/${locale}/compare`,
            label: dict.nav.compare,
            description: dict.nav.descriptions.compare,
            icon: GitCompareArrows,
          },
          {
            href: `/${locale}/calendar`,
            label: dict.nav.calendar,
            description: dict.nav.descriptions.calendar,
            icon: CalendarDays,
          },
        ],
      },
      {
        id: "tools",
        label: dict.nav.sections.tools,
        items: [
          {
            href: `/${locale}/calculators`,
            label: dict.nav.calculators,
            description: dict.nav.descriptions.calculators,
            icon: Calculator,
          },
          {
            href: `/${locale}/brokers`,
            label: dict.nav.brokers,
            description: dict.nav.descriptions.brokers,
            icon: Building2,
          },
        ],
      },
      {
        id: "insights",
        label: dict.nav.sections.insights,
        items: [
          {
            href: `/${locale}/economy`,
            label: dict.nav.economy,
            description: dict.nav.descriptions.economy,
            icon: Globe,
          },
          {
            href: `/${locale}/news`,
            label: dict.nav.news,
            description: dict.nav.descriptions.news,
            icon: Newspaper,
          },
          {
            href: `/${locale}/academy`,
            label: dict.nav.academy,
            description: dict.nav.descriptions.academy,
            icon: GraduationCap,
          },
        ],
      },
      {
        id: "mySpace",
        label: dict.nav.sections.mySpace,
        items: [
          {
            href: `/${locale}/dashboard`,
            label: dict.nav.dashboard,
            description: dict.nav.descriptions.dashboard,
            icon: LayoutDashboard,
          },
          {
            href: `/${locale}/portfolios`,
            label: dict.nav.portfolios,
            description: dict.nav.descriptions.portfolios,
            icon: Briefcase,
          },
          {
            href: `/${locale}/finance`,
            label: dict.nav.finance,
            description: dict.nav.descriptions.finance,
            icon: Wallet,
          },
          {
            href: `/${locale}/alerts`,
            label: dict.nav.alerts,
            description: dict.nav.descriptions.alerts,
            icon: Bell,
          },
        ],
      },
    ],
    [dict, locale],
  );

  // Close menus on route change
  React.useEffect(() => {
    setOpenSection(null);
    setMobileMenuOpen(false);
  }, [pathname]);

  // Close desktop dropdown on outside click or Escape
  React.useEffect(() => {
    const handlePointerDown = (event: MouseEvent) => {
      if (navRef.current && !navRef.current.contains(event.target as Node)) {
        setOpenSection(null);
      }
    };
    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key === "Escape") {
        setOpenSection(null);
        setMobileMenuOpen(false);
      }
    };
    document.addEventListener("mousedown", handlePointerDown);
    window.addEventListener("keydown", handleKeyDown);
    return () => {
      document.removeEventListener("mousedown", handlePointerDown);
      window.removeEventListener("keydown", handleKeyDown);
    };
  }, []);

  const isItemActive = (href: string) => pathname.startsWith(href);
  const isSectionActive = (section: NavSection) =>
    section.items.some((item) => isItemActive(item.href));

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

  const ThemeIcon = themeMode === "dark" ? Moon : themeMode === "system" ? Monitor : Sun;
  const themeLabel =
    themeMode === "dark"
      ? dict.header.themeDark
      : themeMode === "system"
        ? dict.header.themeSystem
        : dict.header.themeLight;

  return (
    <div className="min-h-screen flex flex-col bg-[var(--background)] text-[var(--foreground)]">
      {/* Sticky Top Navigation Bar */}
      <header className="sticky top-0 z-40 border-b border-[var(--border)] bg-[var(--surface)]/95 backdrop-blur">
        <div className="mx-auto w-full max-w-7xl h-14 px-4 lg:px-6 flex items-center justify-between gap-3">
          {/* Left: Brand + Top-Level Sections with Dropdown Subsections */}
          <div className="flex items-center gap-4 min-w-0">
            <Link
              href={`/${locale}`}
              className="flex items-center gap-2 font-bold tracking-tight text-[var(--primary)] shrink-0"
            >
              <span className="inline-flex h-7 w-7 shrink-0 items-center justify-center rounded-[6px] bg-[var(--primary)] text-xs font-bold text-[var(--primary-foreground)]">
                FH
              </span>
              <span className="text-base">{dict.brand.name}</span>
            </Link>

            <nav
              ref={navRef}
              aria-label="Main navigation"
              className="hidden lg:flex items-center gap-1"
            >
              {sections.map((section) => {
                const active = isSectionActive(section);
                const isOpen = openSection === section.id;

                return (
                  <div
                    key={section.id}
                    className="relative"
                    onMouseEnter={() => setOpenSection(section.id)}
                    onMouseLeave={() => setOpenSection((prev) => (prev === section.id ? null : prev))}
                  >
                    <button
                      type="button"
                      aria-expanded={isOpen}
                      aria-haspopup="menu"
                      onClick={() => setOpenSection((prev) => (prev === section.id ? null : section.id))}
                      className={cn(
                        "inline-flex items-center gap-1 rounded-[6px] px-3 py-1.5 text-sm font-medium transition-colors cursor-pointer",
                        active || isOpen
                          ? "bg-[var(--surface-muted)] text-[var(--primary)]"
                          : "text-[var(--muted-foreground)] hover:bg-[var(--surface-muted)] hover:text-[var(--foreground)]",
                      )}
                    >
                      <span>{section.label}</span>
                      <ChevronDown
                        className={cn(
                          "h-3.5 w-3.5 transition-transform duration-150",
                          isOpen && "rotate-180",
                        )}
                      />
                    </button>

                    {isOpen && (
                      <div
                        role="menu"
                        className="absolute left-0 top-full pt-1.5 w-[320px] z-50"
                      >
                        <div className="rounded-[8px] border border-[var(--border)] bg-[var(--surface)] p-2 shadow-lg">
                          <div className="space-y-1">
                            {section.items.map((item) => {
                              const Icon = item.icon;
                              const itemActive = isItemActive(item.href);
                              return (
                                <Link
                                  key={item.href}
                                  href={item.href}
                                  role="menuitem"
                                  onClick={() => setOpenSection(null)}
                                  className={cn(
                                    "flex items-start gap-3 rounded-[6px] p-2.5 transition-colors",
                                    itemActive
                                      ? "bg-[var(--surface-muted)]"
                                      : "hover:bg-[var(--surface-muted)]/70",
                                  )}
                                >
                                  <span
                                    className={cn(
                                      "mt-0.5 inline-flex h-8 w-8 shrink-0 items-center justify-center rounded-[6px] border border-[var(--border)] bg-[var(--background)]",
                                      itemActive
                                        ? "text-[var(--primary)] border-[var(--primary)]/30"
                                        : "text-[var(--muted-foreground)]",
                                    )}
                                  >
                                    <Icon className="h-4 w-4" />
                                  </span>
                                  <span className="min-w-0">
                                    <span
                                      className={cn(
                                        "block text-sm font-semibold leading-tight",
                                        itemActive
                                          ? "text-[var(--primary)]"
                                          : "text-[var(--foreground)]",
                                      )}
                                    >
                                      {item.label}
                                    </span>
                                    <span className="mt-0.5 block text-xs leading-snug text-[var(--muted-foreground)]">
                                      {item.description}
                                    </span>
                                  </span>
                                </Link>
                              );
                            })}
                          </div>
                        </div>
                      </div>
                    )}
                  </div>
                );
              })}
            </nav>
          </div>

          {/* Right: Search + Global Controls + Account */}
          <div className="flex items-center gap-1.5 sm:gap-2">
            <CommandSearch locale={locale} dict={dict} />

            {/* Density Toggle: Essential / Pro */}
            <div
              className="hidden sm:inline-flex items-center rounded-[6px] border border-[var(--border)] bg-[var(--background)] p-0.5"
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
              className="hidden md:inline-flex h-8 rounded-[6px] border border-[var(--border)] bg-[var(--surface)] px-2 text-xs font-medium text-[var(--foreground)] tabular-nums focus:outline-none focus:ring-2 focus:ring-[var(--primary)] cursor-pointer"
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
              className="h-8 px-2 text-xs uppercase font-semibold"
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
            </Button>

            {/* Account Actions */}
            {user ? (
              <div className="hidden sm:flex items-center gap-1.5">
                <Link href={`/${locale}/dashboard`}>
                  <Badge variant="secondary" className="h-8 px-2.5 text-xs">
                    {user.first_name || user.email}
                  </Badge>
                </Link>
                <Button
                  variant="ghost"
                  size="icon"
                  onClick={handleLogout}
                  aria-label={dict.nav.logout}
                  title={dict.nav.logout}
                  className="h-8 w-8 text-[var(--muted-foreground)] hover:text-[var(--foreground)]"
                >
                  <LogOut className="h-4 w-4" />
                </Button>
              </div>
            ) : (
              <div className="hidden sm:flex items-center gap-1.5">
                <Button asChild size="sm" className="h-8">
                  <Link href={`/${locale}/login`}>{dict.nav.login}</Link>
                </Button>
              </div>
            )}

            {/* Mobile Menu Trigger */}
            <Button
              variant="outline"
              size="icon"
              onClick={() => setMobileMenuOpen((prev) => !prev)}
              aria-label={mobileMenuOpen ? dict.nav.closeMenu : dict.nav.openMenu}
              aria-expanded={mobileMenuOpen}
              className="lg:hidden h-8 w-8"
            >
              {mobileMenuOpen ? <X className="h-4 w-4" /> : <Menu className="h-4 w-4" />}
            </Button>
          </div>
        </div>

        {/* Mobile Dropdown Drawer with Sections & Subsections */}
        {mobileMenuOpen && (
          <div className="lg:hidden border-t border-[var(--border)] bg-[var(--surface)] px-4 py-4 max-h-[calc(100vh-3.5rem)] overflow-y-auto space-y-5">
            {sections.map((section) => (
              <div key={section.id} className="space-y-1.5">
                <p className="px-2 text-[11px] font-semibold uppercase tracking-wider text-[var(--muted-foreground)]">
                  {section.label}
                </p>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-1.5">
                  {section.items.map((item) => {
                    const Icon = item.icon;
                    const itemActive = isItemActive(item.href);
                    return (
                      <Link
                        key={item.href}
                        href={item.href}
                        onClick={() => setMobileMenuOpen(false)}
                        className={cn(
                          "flex items-start gap-2.5 rounded-[6px] p-2.5 border transition-colors",
                          itemActive
                            ? "border-[var(--primary)]/30 bg-[var(--surface-muted)]"
                            : "border-transparent hover:bg-[var(--surface-muted)]/60",
                        )}
                      >
                        <Icon
                          className={cn(
                            "h-4 w-4 mt-0.5 shrink-0",
                            itemActive ? "text-[var(--primary)]" : "text-[var(--muted-foreground)]",
                          )}
                        />
                        <span className="min-w-0">
                          <span
                            className={cn(
                              "block text-sm font-semibold leading-tight",
                              itemActive ? "text-[var(--primary)]" : "text-[var(--foreground)]",
                            )}
                          >
                            {item.label}
                          </span>
                          <span className="mt-0.5 block text-xs text-[var(--muted-foreground)]">
                            {item.description}
                          </span>
                        </span>
                      </Link>
                    );
                  })}
                </div>
              </div>
            ))}

            <div className="border-t border-[var(--border)] pt-3 flex flex-wrap items-center justify-between gap-2">
              {user ? (
                <Button variant="outline" size="sm" onClick={handleLogout} className="w-full sm:w-auto">
                  <LogOut className="h-3.5 w-3.5" />
                  {dict.nav.logout}
                </Button>
              ) : (
                <div className="flex items-center gap-2 w-full sm:w-auto">
                  <Button asChild size="sm" className="flex-1 sm:flex-none">
                    <Link href={`/${locale}/login`}>
                      <LogIn className="h-3.5 w-3.5" />
                      {dict.nav.login}
                    </Link>
                  </Button>
                  <Button asChild variant="outline" size="sm" className="flex-1 sm:flex-none">
                    <Link href={`/${locale}/register`}>
                      <UserPlus className="h-3.5 w-3.5" />
                      {dict.nav.register}
                    </Link>
                  </Button>
                </div>
              )}
            </div>
          </div>
        )}
      </header>

      {/* Main Content Area */}
      <main className="flex-1 mx-auto w-full max-w-7xl px-4 lg:px-6 py-6">
        {children}
      </main>
    </div>
  );
}
