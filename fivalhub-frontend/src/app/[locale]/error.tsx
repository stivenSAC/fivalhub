"use client";

import * as React from "react";
import Link from "next/link";
import { AlertTriangle, Home, RotateCcw } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

interface LocaleErrorProps {
  error: Error & { digest?: string };
  reset: () => void;
}

export default function LocaleError({ error, reset }: LocaleErrorProps) {
  React.useEffect(() => {
    console.error("FivalHub route error boundary:", error);
  }, [error]);

  return (
    <section className="py-10 flex items-center justify-center">
      <Card className="w-full max-w-lg">
        <CardHeader className="space-y-2">
          <div className="flex items-center justify-between">
            <Badge variant="outline" className="font-mono-num">
              HTTP 500
            </Badge>
            <AlertTriangle className="h-4 w-4 text-amber-600" />
          </div>
          <CardTitle className="text-xl">
            Error temporal al cargar esta vista · Temporary view error
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-5">
          <p className="text-sm text-[var(--muted-foreground)] leading-relaxed">
            Ocurrió un inconveniente inesperado al procesar esta página. Tus datos no se han visto
            afectados; intenta recargar la vista o volver al inicio.
          </p>
          <p className="text-xs text-[var(--muted-foreground)] leading-relaxed">
            An unexpected error occurred while rendering this view. Please try again or return to
            the home hub.
          </p>

          <div className="flex flex-wrap gap-2">
            <Button type="button" size="sm" onClick={() => reset()}>
              <RotateCcw className="h-3.5 w-3.5" />
              Reintentar / Try again
            </Button>
            <Button asChild size="sm" variant="outline">
              <Link href="/es">
                <Home className="h-3.5 w-3.5" />
                Inicio / Home
              </Link>
            </Button>
          </div>
        </CardContent>
      </Card>
    </section>
  );
}
