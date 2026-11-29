"use client";

import * as React from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import type { Dictionary, Locale } from "@/i18n/config";
import { extractApiErrorMessage } from "@/lib/errors";
import {
  createPasswordResetConfirmSchema,
  type PasswordResetConfirmFormValues,
} from "@/schemas/auth";
import { confirmPasswordReset } from "@/services/auth";

export function PasswordResetConfirmForm({
  locale,
  dict,
}: {
  locale: Locale;
  dict: Dictionary;
}) {
  const searchParams = useSearchParams();
  const initialToken = searchParams.get("token") ?? "";
  const [serverError, setServerError] = React.useState<string | null>(null);
  const [done, setDone] = React.useState(false);

  const schema = React.useMemo(() => createPasswordResetConfirmSchema(dict), [dict]);
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<PasswordResetConfirmFormValues>({
    resolver: zodResolver(schema),
    defaultValues: { token: initialToken, new_password: "" },
  });

  const onSubmit = async (values: PasswordResetConfirmFormValues) => {
    setServerError(null);
    try {
      await confirmPasswordReset(values);
      setDone(true);
    } catch (err) {
      setServerError(extractApiErrorMessage(err, dict.auth.genericError));
    }
  };

  return (
    <Card className="mx-auto w-full max-w-md">
      <CardHeader>
        <CardTitle>{dict.auth.resetConfirmTitle}</CardTitle>
        <CardDescription>{dict.auth.resetConfirmSubtitle}</CardDescription>
      </CardHeader>
      <CardContent>
        {done ? (
          <div className="space-y-4">
            <p className="rounded-[6px] border border-[var(--bullish)]/30 bg-[var(--bullish-bg)] px-3 py-2 text-xs text-[var(--bullish)]">
              {dict.auth.resetConfirmSuccess}
            </p>
            <Button asChild className="w-full">
              <Link href={`/${locale}/login`}>{dict.nav.login}</Link>
            </Button>
          </div>
        ) : (
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
            <div className="space-y-1.5">
              <Label htmlFor="reset-token">{dict.auth.token}</Label>
              <Input id="reset-token" type="text" {...register("token")} />
              {errors.token && (
                <p className="text-xs text-[var(--bearish)]">{errors.token.message}</p>
              )}
            </div>

            <div className="space-y-1.5">
              <Label htmlFor="reset-new-password">{dict.auth.newPassword}</Label>
              <Input
                id="reset-new-password"
                type="password"
                autoComplete="new-password"
                {...register("new_password")}
              />
              {errors.new_password && (
                <p className="text-xs text-[var(--bearish)]">{errors.new_password.message}</p>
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
              {isSubmitting ? dict.auth.submitting : dict.auth.submitResetConfirm}
            </Button>
          </form>
        )}
      </CardContent>
    </Card>
  );
}
