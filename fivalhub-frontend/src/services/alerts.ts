import { apiFetch } from "@/lib/api-client";
import type { components } from "@/types/api";

export type Favorite = components["schemas"]["Favorite"];
export type FavoriteCreate = components["schemas"]["FavoriteCreate"];
export type FavoriteObjectType = components["schemas"]["ObjectTypeEnum"];
export type Alert = components["schemas"]["Alert"];
export type AlertCreate = components["schemas"]["AlertCreate"];
export type AlertUpdate = components["schemas"]["PatchedAlertUpdate"];
export type AlertConditionType = components["schemas"]["ConditionTypeEnum"];
export type AlertFrequency = components["schemas"]["AlertFrequencyEnum"];
export type Notification = components["schemas"]["Notification"];
export type MarkAllReadResponse = components["schemas"]["MarkAllReadResponse"];

export function listFavorites(objectType?: FavoriteObjectType): Promise<Favorite[]> {
  const qs = objectType ? `?object_type=${encodeURIComponent(objectType)}` : "";
  return apiFetch<Favorite[]>(`/favorites/${qs}`, { method: "GET" });
}

export function createFavorite(payload: FavoriteCreate): Promise<Favorite> {
  return apiFetch<Favorite>("/favorites/", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function deleteFavorite(id: string): Promise<void> {
  return apiFetch<void>(`/favorites/${encodeURIComponent(id)}/`, {
    method: "DELETE",
  });
}

export function listAlerts(): Promise<Alert[]> {
  return apiFetch<Alert[]>("/alerts/", { method: "GET" });
}

export function createAlert(payload: AlertCreate): Promise<Alert> {
  return apiFetch<Alert>("/alerts/", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function updateAlert(id: string, payload: AlertUpdate): Promise<Alert> {
  return apiFetch<Alert>(`/alerts/${encodeURIComponent(id)}/`, {
    method: "PATCH",
    body: JSON.stringify(payload),
  });
}

export function deleteAlert(id: string): Promise<void> {
  return apiFetch<void>(`/alerts/${encodeURIComponent(id)}/`, {
    method: "DELETE",
  });
}

export function listNotifications(unreadOnly = false): Promise<Notification[]> {
  const qs = unreadOnly ? "?unread=true" : "";
  return apiFetch<Notification[]>(`/notifications/${qs}`, { method: "GET" });
}

export function setNotificationRead(id: string, isRead: boolean): Promise<Notification> {
  return apiFetch<Notification>(`/notifications/${encodeURIComponent(id)}/`, {
    method: "PATCH",
    body: JSON.stringify({ is_read: isRead }),
  });
}

export function markAllNotificationsRead(): Promise<MarkAllReadResponse> {
  return apiFetch<MarkAllReadResponse>("/notifications/mark-all-read/", {
    method: "POST",
  });
}
