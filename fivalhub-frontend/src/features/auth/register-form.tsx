"use client";

import * as React from "react";
import Link from "next/link";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { CheckCircle2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import type { Dictionary, Locale } from "@/i18n/config";
import { extractApiErrorMessage } from "@/lib/errors";
import { createRegisterSchema, type RegisterFormValues } from "@/schemas/auth";
import { registerAccount } from "@/services/auth";

export function RegisterForm({ locale, dict }: { locale: Locale; dict: Dictionary }) {
  const [serverError, setServerError] = React.useState<string | null>(null);
  const [registeredEmail, setRegisteredEmail] = React.useState<string | null>(null);

  const schema = React.useMemo(() => createRegisterSchema(dict), [dict]);
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<RegisterFormValues>({
    resolver: zodResolver(schema),
    defaultValues: { email: "", password: "", first_name: "", last_name: "" },
  });

  const onSubmit = async (values: RegisterFormValues) => {
    setServerError(null);
    try {
      const res = await registerAccount({
        email: values.email,
        password: values.password,
        first_name: values.first_name ?? "",
        last_name: values.last_name ?? "",
      });
      setRegisteredEmail(res.email);
    } catch (err) {
      setServerError(extractApiErrorMessage(err, dict.auth.genericError));
    }
  };

  if (registeredEmail) {
    return (
      <Card className="mx-auto w-full max-w-md">
        <CardHeader>
          <div className="flex items-center gap-2 text-[var(--bullish)]">
            <CheckCircle2 className="h-5 w-5" />
            <CardTitle>{dict.auth.registerSuccessTitle}</CardTitle>
          </div>
          <CardDescription>{dict.auth.registerSuccessBody}</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <p className="rounded-[6px] border border-[var(--border)] bg-[var(--surface-muted)] px-3 py-2 text-xs font-mono">
            {registeredEmail}
          </p>
          <div className="flex gap-2">
            <Button asChild variant="default" className="flex-1">
              <Link href={`/${locale}/verify-email`}>{dict.auth.verifyTitle}</Link>
            </Button>
            <Button asChild variant="outline" className="flex-1">
              <Link href={`/${locale}/login`}>{dict.nav.login}</Link>
            </Button>
          </div>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card className="mx-auto w-full max-w-md">
      <CardHeader>
        <CardTitle>{dict.auth.registerTitle}</CardTitle>
        <CardDescription>{dict.auth.registerSubtitle}</CardDescription>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div className="space-y-1.5">
              <Label htmlFor="register-first-name">{dict.auth.firstName}</Label>
              <Input id="register-first-name" type="text" {...register("first_name")} />
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="register-last-name">{dict.auth.lastName}</Label>
              <Input id="register-last-name" type="text" {...register("last_name")} />
            </div>
          </div>

          <div className="space-y-1.5">
            <Label htmlFor="register-email">{dict.auth.email}</Label>
            <Input
              id="register-email"
              type="email"
              autoComplete="email"
              {...register("email")}
            />
            {errors.email && (
              <p className="text-xs text-[var(--bearish)]">{errors.email.message}</p>
            )}
          </div>

          <div className="space-y-1.5">
            <Label htmlFor="register-password">{dict.auth.password}</Label>
            <Input
              id="register-password"
              type="password"
              autoComplete="new-password"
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
            {isSubmitting ? dict.auth.submitting : dict.auth.submitRegister}
          </Button>
        </form>

        <p className="mt-4 text-center text-xs text-[var(--muted-foreground)]">
          {dict.auth.hasAccount}{" "}
          <Link href={`/${locale}/login`} className="font-medium text-[var(--primary)] hover:underline">
            {dict.nav.login}
          </Link>
        </p>
      </CardContent>
    </Card>
  );
}
