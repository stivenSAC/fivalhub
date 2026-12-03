"use client";

import * as React from "react";
import Link from "next/link";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { useAuth } from "@/features/auth/auth-provider";
import type { Dictionary, Locale } from "@/i18n/config";
import { extractApiErrorMessage } from "@/lib/errors";
import { formatDecimal } from "@/lib/formatters";
import {
  createAlert,
  deleteAlert,
  deleteFavorite,
  listAlerts,
  listFavorites,
  listNotifications,
  markAllNotificationsRead,
  setNotificationRead,
  updateAlert,
  type Alert,
  type AlertConditionType,
  type AlertFrequency,
  type Favorite,
  type Notification,
} from "@/services/alerts";

interface AlertsWorkspaceProps {
  locale: Locale;
  dict: Dictionary;
}

export function AlertsWorkspace({ locale, dict }: AlertsWorkspaceProps) {
  const { user, isLoading: authLoading, baseCurrency } = useAuth();
  const [alerts, setAlerts] = React.useState<Alert[]>([]);
  const [notifications, setNotifications] = React.useState<Notification[]>([]);
  const [favorites, setFavorites] = React.useState<Favorite[]>([]);
  const [error, setError] = React.useState<string | null>(null);

  const [instrumentSlug, setInstrumentSlug] = React.useState("");
  const [conditionType, setConditionType] = React.useState<AlertConditionType>("PRICE_ABOVE");
  const [threshold, setThreshold] = React.useState("200");
  const [frequency, setFrequency] = React.useState<AlertFrequency>("ONCE");

  const refreshAll = React.useCallback(async () => {
    if (!user) return;
    try {
      const [al, notifs, favs] = await Promise.all([
        listAlerts(),
        listNotifications(false),
        listFavorites(),
      ]);
      setAlerts(al);
      setNotifications(notifs);
      setFavorites(favs);
    } catch (err) {
      setError(extractApiErrorMessage(err, dict.alerts.errorGeneric));
    }
  }, [user, dict.alerts.errorGeneric]);

  React.useEffect(() => {
    if (!user) return;
    void refreshAll();
  }, [user, refreshAll]);

  const handleCreateAlert = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!instrumentSlug.trim()) return;
    setError(null);
    try {
      await createAlert({
        instrument_slug: instrumentSlug.trim(),
        condition_type: conditionType,
        threshold,
        currency: baseCurrency || "USD",
        frequency,
      });
      setInstrumentSlug("");
      await refreshAll();
    } catch (err) {
      setError(extractApiErrorMessage(err, dict.alerts.errorGeneric));
    }
  };

  const handleToggleAlert = async (alert: Alert) => {
    try {
      await updateAlert(alert.id, { is_active: !alert.is_active });
      await refreshAll();
    } catch (err) {
      setError(extractApiErrorMessage(err, dict.alerts.errorGeneric));
    }
  };

  if (authLoading) {
    return (
      <div className="h-40 rounded-[8px] border border-[var(--border)] bg-[var(--surface)] animate-pulse" />
    );
  }

  if (!user) {
    return (
      <Card className="max-w-xl">
        <CardHeader>
          <CardTitle>{dict.alerts.loginRequiredTitle}</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <p className="text-sm text-[var(--muted-foreground)]">{dict.alerts.loginRequiredBody}</p>
          <Button asChild>
            <Link href={`/${locale}/login`}>{dict.nav.login}</Link>
          </Button>
        </CardContent>
      </Card>
    );
  }

  const unreadCount = notifications.filter((n) => !n.is_read).length;

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-[var(--foreground)]">
          {dict.alerts.title}
        </h1>
        <p className="text-sm text-[var(--muted-foreground)]">{dict.alerts.subtitle}</p>
      </div>

      {error && (
        <div
          role="alert"
          className="rounded-[6px] bg-[var(--bearish-bg)] px-3 py-2 text-xs text-[var(--bearish)]"
        >
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        <Card className="lg:col-span-5">
          <CardHeader>
            <CardTitle>{dict.alerts.createTitle}</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <form onSubmit={handleCreateAlert} className="space-y-3">
              <div className="space-y-1">
                <Label htmlFor="alert-slug">{dict.alerts.instrumentSlug}</Label>
                <Input
                  id="alert-slug"
                  placeholder={dict.alerts.instrumentPlaceholder}
                  value={instrumentSlug}
                  onChange={(e) => setInstrumentSlug(e.target.value)}
                />
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div className="space-y-1">
                  <Label htmlFor="alert-cond">{dict.alerts.condition}</Label>
                  <select
                    id="alert-cond"
                    value={conditionType}
                    onChange={(e) => setConditionType(e.target.value as AlertConditionType)}
                    className="flex h-9 w-full rounded-[6px] border border-[var(--border)] bg-[var(--surface)] px-2 text-sm"
                  >
                    <option value="PRICE_ABOVE">PRICE_ABOVE</option>
                    <option value="PRICE_BELOW">PRICE_BELOW</option>
                    <option value="CHANGE_PERCENT_UP">CHANGE_PERCENT_UP</option>
                    <option value="CHANGE_PERCENT_DOWN">CHANGE_PERCENT_DOWN</option>
                  </select>
                </div>
                <div className="space-y-1">
                  <Label htmlFor="alert-threshold">{dict.alerts.threshold}</Label>
                  <Input
                    id="alert-threshold"
                    value={threshold}
                    onChange={(e) => setThreshold(e.target.value)}
                  />
                </div>
              </div>
              <div className="space-y-1">
                <Label htmlFor="alert-freq">{dict.alerts.frequency}</Label>
                <select
                  id="alert-freq"
                  value={frequency}
                  onChange={(e) => setFrequency(e.target.value as AlertFrequency)}
                  className="flex h-9 w-full rounded-[6px] border border-[var(--border)] bg-[var(--surface)] px-2 text-sm"
                >
                  <option value="ONCE">ONCE</option>
                  <option value="DAILY">DAILY</option>
                  <option value="ALWAYS">ALWAYS</option>
                </select>
              </div>
              <Button type="submit" className="w-full" size="sm">
                {dict.alerts.createButton}
              </Button>
            </form>

            <div className="pt-3 border-t border-[var(--border)]">
              <h3 className="text-xs font-semibold text-[var(--muted-foreground)] mb-2">
                {dict.alerts.activeAlertsTitle}
              </h3>
              {alerts.length === 0 ? (
                <p className="text-xs text-[var(--muted-foreground)]">{dict.alerts.alertsEmpty}</p>
              ) : (
                <ul className="divide-y divide-[var(--border)]">
                  {alerts.map((al) => (
                    <li key={al.id} className="py-2 flex items-center justify-between gap-2 text-xs">
                      <div className="min-w-0">
                        <p className="font-semibold truncate">{al.instrument_name}</p>
                        <p className="text-[11px] text-[var(--muted-foreground)] font-mono-num">
                          {al.condition_type} · {formatDecimal(al.threshold, locale, 2)} {al.currency} · {al.frequency}
                        </p>
                      </div>
                      <div className="flex items-center gap-1.5 shrink-0">
                        <Badge variant={al.is_active ? "bullish" : "outline"}>
                          {al.is_active ? dict.alerts.statusActive : dict.alerts.statusPaused}
                        </Badge>
                        <Button
                          type="button"
                          variant="outline"
                          size="sm"
                          onClick={() => void handleToggleAlert(al)}
                        >
                          {al.is_active ? dict.alerts.togglePause : dict.alerts.toggleActivate}
                        </Button>
                        <Button
                          type="button"
                          variant="ghost"
                          size="sm"
                          onClick={() => void deleteAlert(al.id).then(refreshAll)}
                        >
                          {dict.alerts.delete}
                        </Button>
                      </div>
                    </li>
                  ))}
                </ul>
              )}
            </div>
          </CardContent>
        </Card>

        <div className="lg:col-span-7 space-y-5">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <CardTitle>{dict.alerts.notificationsTitle}</CardTitle>
                {unreadCount > 0 && <Badge variant="bullish">{unreadCount}</Badge>}
              </div>
              {unreadCount > 0 && (
                <Button
                  type="button"
                  variant="outline"
                  size="sm"
                  onClick={() => void markAllNotificationsRead().then(refreshAll)}
                >
                  {dict.alerts.markAllRead}
                </Button>
              )}
            </CardHeader>
            <CardContent>
              {notifications.length === 0 ? (
                <p className="text-xs text-[var(--muted-foreground)]">
                  {dict.alerts.notificationsEmpty}
                </p>
              ) : (
                <ul className="divide-y divide-[var(--border)]">
                  {notifications.map((n) => (
                    <li key={n.id} className="py-2.5 flex items-start justify-between gap-3 text-xs">
                      <div className="space-y-0.5">
                        <div className="flex items-center gap-2">
                          <span className="font-semibold">{n.title}</span>
                          <Badge variant={n.is_read ? "outline" : "bullish"}>
                            {n.is_read ? dict.alerts.readBadge : dict.alerts.unreadBadge}
                          </Badge>
                        </div>
                        <p className="text-[var(--muted-foreground)]">{n.message}</p>
                      </div>
                      {!n.is_read && (
                        <Button
                          type="button"
                          variant="outline"
                          size="sm"
                          onClick={() => void setNotificationRead(n.id, true).then(refreshAll)}
                        >
                          {dict.alerts.markRead}
                        </Button>
                      )}
                    </li>
                  ))}
                </ul>
              )}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>{dict.alerts.favoritesTitle}</CardTitle>
            </CardHeader>
            <CardContent>
              {favorites.length === 0 ? (
                <p className="text-xs text-[var(--muted-foreground)]">
                  {dict.alerts.favoritesEmpty}
                </p>
              ) : (
                <ul className="divide-y divide-[var(--border)]">
                  {favorites.map((fav) => (
                    <li key={fav.id} className="py-2 flex items-center justify-between text-xs">
                      <div className="font-mono-num">
                        <Badge variant="outline" className="mr-2">
                          {fav.object_type}
                        </Badge>
                        <span>{fav.object_id}</span>
                      </div>
                      <Button
                        type="button"
                        variant="ghost"
                        size="sm"
                        onClick={() => void deleteFavorite(fav.id).then(refreshAll)}
                      >
                        {dict.alerts.delete}
                      </Button>
                    </li>
                  ))}
                </ul>
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
