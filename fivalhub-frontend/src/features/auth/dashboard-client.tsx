"use client";

import * as React from "react";
import Link from "next/link";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { CheckCircle2, ShieldCheck } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Skeleton } from "@/components/ui/skeleton";
import { SUPPORTED_CURRENCIES, useAuth } from "@/features/auth/auth-provider";
import type { Dictionary, Locale } from "@/i18n/config";
import { extractApiErrorMessage } from "@/lib/errors";
import { createProfileUpdateSchema, type ProfileUpdateFormValues } from "@/schemas/auth";

export function DashboardClient({ locale, dict }: { locale: Locale; dict: Dictionary }) {
  const { user, isLoading, updateMe } = useAuth();
  const [statusMessage, setStatusMessage] = React.useState<string | null>(null);
  const [errorMessage, setErrorMessage] = React.useState<string | null>(null);

  const schema = React.useMemo(() => createProfileUpdateSchema(dict), [dict]);
  const {
    register,
    handleSubmit,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<ProfileUpdateFormValues>({
    resolver: zodResolver(schema),
    defaultValues: {
      bio: "",
      country: "US",
      phone_number: "",
      preferred_language: locale,
      base_currency: "USD",
      theme_mode: "light",
      display_density: "essential",
    },
  });

  React.useEffect(() => {
    if (!user) return;
    reset({
      bio: user.profile?.bio ?? "",
      country: user.profile?.country ?? "US",
      phone_number: user.profile?.phone_number ?? "",
      preferred_language: user.preference?.preferred_language ?? locale,
      base_currency: user.preference?.base_currency ?? "USD",
      theme_mode: user.preference?.theme_mode ?? "light",
      display_density: user.preference?.display_density ?? "essential",
    });
  }, [user, locale, reset]);

  if (isLoading) {
    return (
      <div className="space-y-4">
        <Skeleton className="h-8 w-48" />
        <Skeleton className="h-64 w-full" />
      </div>
    );
  }

  if (!user) {
    return (
      <Card className="max-w-lg">
        <CardHeader>
          <CardTitle>{dict.dashboard.unauthenticatedTitle}</CardTitle>
          <CardDescription>{dict.dashboard.unauthenticatedBody}</CardDescription>
        </CardHeader>
        <CardContent className="flex gap-2">
          <Button asChild>
            <Link href={`/${locale}/login`}>{dict.nav.login}</Link>
          </Button>
          <Button asChild variant="outline">
            <Link href={`/${locale}/register`}>{dict.nav.register}</Link>
          </Button>
        </CardContent>
      </Card>
    );
  }

  const onSubmit = async (values: ProfileUpdateFormValues) => {
    setStatusMessage(null);
    setErrorMessage(null);
    try {
      await updateMe(values);
      setStatusMessage(dict.dashboard.savedSuccess);
    } catch (err) {
      setErrorMessage(extractApiErrorMessage(err, dict.dashboard.saveError));
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold tracking-tight">{dict.dashboard.title}</h1>
          <p className="text-sm text-[var(--muted-foreground)]">{dict.dashboard.subtitle}</p>
        </div>
        <div className="flex items-center gap-2">
          {user.is_verified && (
            <Badge variant="bullish">
              <ShieldCheck className="h-3.5 w-3.5" />
              {dict.dashboard.verifiedBadge}
            </Badge>
          )}
          <Badge variant="outline">
            {dict.dashboard.roleLabel}: {user.role}
          </Badge>
        </div>
      </div>

      <form onSubmit={handleSubmit(onSubmit)} className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle>{dict.dashboard.profileSection}</CardTitle>
            <CardDescription className="font-mono text-xs">{user.email}</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-1.5">
              <Label htmlFor="profile-bio">{dict.dashboard.bio}</Label>
              <Input id="profile-bio" type="text" {...register("bio")} />
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div className="space-y-1.5">
                <Label htmlFor="profile-country">{dict.dashboard.country}</Label>
                <Input
                  id="profile-country"
                  type="text"
                  maxLength={2}
                  className="uppercase font-mono"
                  {...register("country")}
                />
                {errors.country && (
                  <p className="text-xs text-[var(--bearish)]">{errors.country.message}</p>
                )}
              </div>

              <div className="space-y-1.5">
                <Label htmlFor="profile-phone">{dict.dashboard.phone}</Label>
                <Input id="profile-phone" type="text" {...register("phone_number")} />
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>{dict.dashboard.preferencesSection}</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid grid-cols-2 gap-3">
              <div className="space-y-1.5">
                <Label htmlFor="pref-language">{dict.header.languageLabel}</Label>
                <select
                  id="pref-language"
                  {...register("preferred_language")}
                  className="flex h-9 w-full rounded-[6px] border border-[var(--border)] bg-[var(--surface)] px-3 text-sm"
                >
                  <option value="es">Español (es)</option>
                  <option value="en">English (en)</option>
                </select>
              </div>

              <div className="space-y-1.5">
                <Label htmlFor="pref-currency">{dict.header.currencyLabel}</Label>
                <select
                  id="pref-currency"
                  {...register("base_currency")}
                  className="flex h-9 w-full rounded-[6px] border border-[var(--border)] bg-[var(--surface)] px-3 text-sm tabular-nums"
                >
                  {SUPPORTED_CURRENCIES.map((cur) => (
                    <option key={cur} value={cur}>
                      {cur}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div className="space-y-1.5">
                <Label htmlFor="pref-theme">{dict.header.themeLabel}</Label>
                <select
                  id="pref-theme"
                  {...register("theme_mode")}
                  className="flex h-9 w-full rounded-[6px] border border-[var(--border)] bg-[var(--surface)] px-3 text-sm"
                >
                  <option value="light">{dict.header.themeLight}</option>
                  <option value="dark">{dict.header.themeDark}</option>
                  <option value="system">{dict.header.themeSystem}</option>
                </select>
              </div>

              <div className="space-y-1.5">
                <Label htmlFor="pref-density">{dict.header.densityLabel}</Label>
                <select
                  id="pref-density"
                  {...register("display_density")}
                  className="flex h-9 w-full rounded-[6px] border border-[var(--border)] bg-[var(--surface)] px-3 text-sm"
                >
                  <option value="essential">{dict.header.densityEssential}</option>
                  <option value="pro">{dict.header.densityPro}</option>
                </select>
              </div>
            </div>

            {statusMessage && (
              <div className="flex items-center gap-2 rounded-[6px] bg-[var(--bullish-bg)] px-3 py-2 text-xs text-[var(--bullish)]">
                <CheckCircle2 className="h-4 w-4 shrink-0" />
                {statusMessage}
              </div>
            )}

            {errorMessage && (
              <div
                role="alert"
                className="rounded-[6px] bg-[var(--bearish-bg)] px-3 py-2 text-xs text-[var(--bearish)]"
              >
                {errorMessage}
              </div>
            )}

            <Button type="submit" disabled={isSubmitting}>
              {isSubmitting ? dict.dashboard.saving : dict.dashboard.saveButton}
            </Button>
          </CardContent>
        </Card>
      </form>
    </div>
  );
}
