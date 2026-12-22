import Link from "next/link";
import { BarChart3, Calculator, Home } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

export default function LocaleNotFound() {
  return (
    <section className="py-10 flex items-center justify-center">
      <Card className="w-full max-w-lg">
        <CardHeader className="space-y-2">
          <div className="flex items-center justify-between">
            <Badge variant="outline" className="font-mono-num">
              404
            </Badge>
            <span className="text-xs text-[var(--muted-foreground)]">FivalHub</span>
          </div>
          <CardTitle className="text-xl">
            Recurso no encontrado · Resource not found
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-5">
          <p className="text-sm text-[var(--muted-foreground)] leading-relaxed">
            El activo, calculadora o página solicitada no existe o ya no está disponible.
          </p>
          <p className="text-xs text-[var(--muted-foreground)] leading-relaxed">
            The requested asset, calculator, or page does not exist or is no longer available.
          </p>

          <div className="flex flex-wrap gap-2">
            <Button asChild size="sm">
              <Link href="/es">
                <Home className="h-3.5 w-3.5" />
                Inicio / Home
              </Link>
            </Button>
            <Button asChild size="sm" variant="outline">
              <Link href="/es/markets">
                <BarChart3 className="h-3.5 w-3.5" />
                Mercados / Markets
              </Link>
            </Button>
            <Button asChild size="sm" variant="outline">
              <Link href="/es/calculators">
                <Calculator className="h-3.5 w-3.5" />
                35 Calculadoras
              </Link>
            </Button>
          </div>
        </CardContent>
      </Card>
    </section>
  );
}
