"use client";

import * as React from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { CheckCircle2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import type { Dictionary, Locale } from "@/i18n/config";
import { extractApiErrorMessage } from "@/lib/errors";
import { createVerifyEmailSchema, type VerifyEmailFormValues } from "@/schemas/auth";
import { verifyEmail } from "@/services/auth";

export function VerifyEmailForm({ locale, dict }: { locale: Locale; dict: Dictionary }) {
  const searchParams = useSearchParams();
  const initialToken = searchParams.get("token") ?? "";
  const [serverError, setServerError] = React.useState<string | null>(null);
  const [verifiedEmail, setVerifiedEmail] = React.useState<string | null>(null);

  const schema = React.useMemo(() => createVerifyEmailSchema(dict), [dict]);
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<VerifyEmailFormValues>({
    resolver: zodResolver(schema),
    defaultValues: { token: initialToken },
  });

  const onSubmit = async (values: VerifyEmailFormValues) => {
    setServerError(null);
    try {
      const res = await verifyEmail(values);
      setVerifiedEmail(res.email);
    } catch (err) {
      setServerError(extractApiErrorMessage(err, dict.auth.genericError));
    }
  };

  if (verifiedEmail) {
    return (
      <Card className="mx-auto w-full max-w-md">
        <CardHeader>
          <div className="flex items-center gap-2 text-[var(--bullish)]">
            <CheckCircle2 className="h-5 w-5" />
            <CardTitle>{dict.auth.verifySuccessTitle}</CardTitle>
          </div>
          <CardDescription>{dict.auth.verifySuccessBody}</CardDescription>
        </CardHeader>
        <CardContent>
          <Button asChild className="w-full">
            <Link href={`/${locale}/login`}>{dict.nav.login}</Link>
          </Button>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card className="mx-auto w-full max-w-md">
      <CardHeader>
        <CardTitle>{dict.auth.verifyTitle}</CardTitle>
        <CardDescription>{dict.auth.verifySubtitle}</CardDescription>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
          <div className="space-y-1.5">
            <Label htmlFor="verify-token">{dict.auth.token}</Label>
            <Input id="verify-token" type="text" {...register("token")} />
            {errors.token && (
              <p className="text-xs text-[var(--bearish)]">{errors.token.message}</p>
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
            {isSubmitting ? dict.auth.submitting : dict.auth.submitVerify}
          </Button>
        </form>
      </CardContent>
    </Card>
  );
}
