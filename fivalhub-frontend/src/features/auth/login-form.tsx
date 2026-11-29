"use client";

import * as React from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { useAuth } from "@/features/auth/auth-provider";
import type { Dictionary, Locale } from "@/i18n/config";
import { extractApiErrorMessage } from "@/lib/errors";
import { createLoginSchema, type LoginFormValues } from "@/schemas/auth";
import { loginAccount } from "@/services/auth";

export function LoginForm({ locale, dict }: { locale: Locale; dict: Dictionary }) {
  const router = useRouter();
  const { refreshUser } = useAuth();
  const [serverError, setServerError] = React.useState<string | null>(null);

  const schema = React.useMemo(() => createLoginSchema(dict), [dict]);
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<LoginFormValues>({
    resolver: zodResolver(schema),
    defaultValues: { email: "", password: "" },
  });

  const onSubmit = async (values: LoginFormValues) => {
    setServerError(null);
    try {
      await loginAccount(values);
      await refreshUser();
      router.push(`/${locale}/dashboard`);
    } catch (err) {
      setServerError(extractApiErrorMessage(err, dict.auth.genericError));
    }
  };

  return (
    <Card className="mx-auto w-full max-w-md">
      <CardHeader>
        <CardTitle>{dict.auth.loginTitle}</CardTitle>
        <CardDescription>{dict.auth.loginSubtitle}</CardDescription>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
          <div className="space-y-1.5">
            <Label htmlFor="login-email">{dict.auth.email}</Label>
            <Input
              id="login-email"
              type="email"
              autoComplete="email"
              {...register("email")}
            />
            {errors.email && (
              <p className="text-xs text-[var(--bearish)]">{errors.email.message}</p>
            )}
          </div>

          <div className="space-y-1.5">
            <div className="flex items-center justify-between">
              <Label htmlFor="login-password">{dict.auth.password}</Label>
              <Link
                href={`/${locale}/password/reset`}
                className="text-xs text-[var(--primary)] hover:underline"
              >
                {dict.auth.forgotPassword}
              </Link>
            </div>
            <Input
              id="login-password"
              type="password"
              autoComplete="current-password"
              {...register("password")}
            />
            {errors.password && (
              <p className="text-xs text-[var(--bearish)]">{errors.password.message}</p>
            )}
          </div>

          {serverError && (
            <div
              role="alert"
              className="rounded-[6px] border border-[var(--bearish)]/30 bg-[var(--bearish-bg)] px-3 py-2 text-xs text-[var(--bearish)]"
            >
              {serverError}
            </div>
          )}

          <Button type="submit" className="w-full" disabled={isSubmitting}>
            {isSubmitting ? dict.auth.submitting : dict.auth.submitLogin}
          </Button>
        </form>

        <p className="mt-4 text-center text-xs text-[var(--muted-foreground)]">
          {dict.auth.noAccount}{" "}
          <Link href={`/${locale}/register`} className="font-medium text-[var(--primary)] hover:underline">
            {dict.nav.register}
          </Link>
        </p>
      </CardContent>
    </Card>
  );
}
