"use client";

import * as React from "react";
import Link from "next/link";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import type { Dictionary, Locale } from "@/i18n/config";
import { extractApiErrorMessage } from "@/lib/errors";
import {
  createPasswordResetRequestSchema,
  type PasswordResetRequestFormValues,
} from "@/schemas/auth";
import { requestPasswordReset } from "@/services/auth";

export function PasswordResetRequestForm({
  locale,
  dict,
}: {
  locale: Locale;
  dict: Dictionary;
}) {
  const [serverError, setServerError] = React.useState<string | null>(null);
  const [sent, setSent] = React.useState(false);

  const schema = React.useMemo(() => createPasswordResetRequestSchema(dict), [dict]);
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<PasswordResetRequestFormValues>({
    resolver: zodResolver(schema),
    defaultValues: { email: "" },
  });

  const onSubmit = async (values: PasswordResetRequestFormValues) => {
    setServerError(null);
    try {
      await requestPasswordReset(values);
      setSent(true);
    } catch (err) {
      setServerError(extractApiErrorMessage(err, dict.auth.genericError));
    }
  };

  return (
    <Card className="mx-auto w-full max-w-md">
      <CardHeader>
        <CardTitle>{dict.auth.resetRequestTitle}</CardTitle>
        <CardDescription>{dict.auth.resetRequestSubtitle}</CardDescription>
      </CardHeader>
      <CardContent>
        {sent ? (
          <div className="space-y-4">
            <p className="rounded-[6px] border border-[var(--bullish)]/30 bg-[var(--bullish-bg)] px-3 py-2 text-xs text-[var(--bullish)]">
              {dict.auth.resetRequestSuccess}
            </p>
            <Button asChild variant="outline" className="w-full">
              <Link href={`/${locale}/login`}>{dict.auth.backToLogin}</Link>
            </Button>
          </div>
        ) : (
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
            <div className="space-y-1.5">
              <Label htmlFor="reset-email">{dict.auth.email}</Label>
              <Input id="reset-email" type="email" autoComplete="email" {...register("email")} />
              {errors.email && (
                <p className="text-xs text-[var(--bearish)]">{errors.email.message}</p>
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
              {isSubmitting ? dict.auth.submitting : dict.auth.submitResetRequest}
            </Button>
          </form>
        )}
      </CardContent>
    </Card>
  );
}
