import { apiFetch } from "@/lib/api-client";
import type { components } from "@/types/api";

export type RegisterPayload = components["schemas"]["Register"];
export type RegisterResponse = components["schemas"]["RegisterResponse"];
export type VerifyEmailPayload = components["schemas"]["VerifyEmail"];
export type VerifyEmailResponse = components["schemas"]["VerifyEmailResponse"];
export type LoginPayload = components["schemas"]["Login"];
export type DetailResponse = components["schemas"]["DetailResponse"];
export type PasswordResetRequestPayload = components["schemas"]["PasswordResetRequest"];
export type PasswordResetConfirmPayload = components["schemas"]["PasswordResetConfirm"];
export type AuthErrorResponse = components["schemas"]["AuthErrorResponse"];

export function registerAccount(payload: RegisterPayload): Promise<RegisterResponse> {
  return apiFetch<RegisterResponse>("/auth/register/", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function verifyEmail(payload: VerifyEmailPayload): Promise<VerifyEmailResponse> {
  return apiFetch<VerifyEmailResponse>("/auth/verify-email/", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function loginAccount(payload: LoginPayload): Promise<DetailResponse> {
  return apiFetch<DetailResponse>("/auth/login/", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function refreshSession(): Promise<DetailResponse> {
  return apiFetch<DetailResponse>("/auth/refresh/", {
    method: "POST",
  });
}

export function logoutAccount(): Promise<DetailResponse> {
  return apiFetch<DetailResponse>("/auth/logout/", {
    method: "POST",
  });
}

export function requestPasswordReset(
  payload: PasswordResetRequestPayload,
): Promise<DetailResponse> {
  return apiFetch<DetailResponse>("/auth/password/reset/", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function confirmPasswordReset(
  payload: PasswordResetConfirmPayload,
): Promise<DetailResponse> {
  return apiFetch<DetailResponse>("/auth/password/confirm/", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}
