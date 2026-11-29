import { apiFetch } from "@/lib/api-client";
import type { components } from "@/types/api";

export type UserMe = components["schemas"]["UserMe"];
export type UserMeUpdate = components["schemas"]["PatchedUserMeUpdate"];
export type ThemeMode = components["schemas"]["ThemeModeEnum"];
export type DisplayDensity = components["schemas"]["DisplayDensityEnum"];
export type PreferredLanguage = components["schemas"]["PreferredLanguageEnum"];

export function fetchCurrentUser(): Promise<UserMe> {
  return apiFetch<UserMe>("/users/me/", {
    method: "GET",
    cache: "no-store",
  });
}

export function updateCurrentUser(payload: UserMeUpdate): Promise<UserMe> {
  return apiFetch<UserMe>("/users/me/", {
    method: "PATCH",
    body: JSON.stringify(payload),
  });
}
