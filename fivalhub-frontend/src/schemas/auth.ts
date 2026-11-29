import { z } from "zod";
import type { Dictionary } from "@/i18n/config";

export function createLoginSchema(dict: Dictionary) {
  return z.object({
    email: z.string().email(dict.auth.validation.invalidEmail),
    password: z.string().min(1, dict.auth.validation.passwordMin),
  });
}

export function createRegisterSchema(dict: Dictionary) {
  return z.object({
    email: z.string().email(dict.auth.validation.invalidEmail),
    password: z.string().min(8, dict.auth.validation.passwordMin),
    first_name: z.string().max(150).optional().or(z.literal("")),
    last_name: z.string().max(150).optional().or(z.literal("")),
  });
}

export function createVerifyEmailSchema(dict: Dictionary) {
  return z.object({
    token: z.string().min(1, dict.auth.validation.tokenRequired),
  });
}

export function createPasswordResetRequestSchema(dict: Dictionary) {
  return z.object({
    email: z.string().email(dict.auth.validation.invalidEmail),
  });
}

export function createPasswordResetConfirmSchema(dict: Dictionary) {
  return z.object({
    token: z.string().min(1, dict.auth.validation.tokenRequired),
    new_password: z.string().min(8, dict.auth.validation.passwordMin),
  });
}

export function createProfileUpdateSchema(dict: Dictionary) {
  return z.object({
    bio: z.string().max(500).optional(),
    country: z
      .string()
      .regex(/^[A-Z]{2}$/, dict.dashboard.validation.countryFormat)
      .optional(),
    phone_number: z.string().max(32).optional(),
    preferred_language: z.enum(["es", "en"]).optional(),
    base_currency: z
      .string()
      .regex(/^[A-Z]{3}$/, dict.dashboard.validation.currencyFormat)
      .optional(),
    theme_mode: z.enum(["light", "dark", "system"]).optional(),
    display_density: z.enum(["essential", "pro"]).optional(),
  });
}

export type LoginFormValues = z.infer<ReturnType<typeof createLoginSchema>>;
export type RegisterFormValues = z.infer<ReturnType<typeof createRegisterSchema>>;
export type VerifyEmailFormValues = z.infer<ReturnType<typeof createVerifyEmailSchema>>;
export type PasswordResetRequestFormValues = z.infer<
  ReturnType<typeof createPasswordResetRequestSchema>
>;
export type PasswordResetConfirmFormValues = z.infer<
  ReturnType<typeof createPasswordResetConfirmSchema>
>;
export type ProfileUpdateFormValues = z.infer<ReturnType<typeof createProfileUpdateSchema>>;
