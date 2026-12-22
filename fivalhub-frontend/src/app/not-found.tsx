import Link from "next/link";
import { ArrowLeft, BarChart3, Calculator, Home } from "lucide-react";
import { Button } from "@/components/ui/button";

export default function RootNotFound() {
  return (
    <main className="min-h-screen bg-[var(--background)] text-[var(--foreground)] flex items-center justify-center px-4 py-12">
      <div className="w-full max-w-lg rounded-[8px] border border-[var(--border)] bg-[var(--surface)] p-8 space-y-6">
        <div className="flex items-center justify-between border-b border-[var(--border)] pb-4">
          <Link href="/es" className="inline-flex items-center gap-2 font-bold tracking-tight">
            <span className="inline-flex h-7 w-7 items-center justify-center rounded-[6px] bg-[var(--primary)] text-xs font-extrabold text-[var(--primary-foreground)]">
              FH
            </span>
            <span>FivalHub</span>
          </Link>
          <span className="font-mono-num text-xs font-semibold text-[var(--primary)] rounded-[6px] border border-[var(--border)] px-2 py-0.5">
            HTTP 404
          </span>
        </div>

        <div className="space-y-2">
          <h1 className="text-2xl font-bold tracking-tight">
            Página no encontrada · Page not found
          </h1>
          <p className="text-sm text-[var(--muted-foreground)] leading-relaxed">
            La dirección que buscas no existe o fue movida. Puedes volver al inicio, explorar los
            mercados globales o abrir nuestras 35 calculadoras financieras.
          </p>
          <p className="text-xs text-[var(--muted-foreground)] leading-relaxed">
            The requested URL could not be found. Return home, browse global markets, or open our 35
            deterministic financial calculators.
          </p>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-2.5 pt-1">
          <Button asChild size="sm">
            <Link href="/es">
              <Home className="h-3.5 w-3.5" />
              Inicio (ES)
            </Link>
          </Button>
          <Button asChild size="sm" variant="outline">
            <Link href="/es/markets">
              <BarChart3 className="h-3.5 w-3.5" />
              Mercados
            </Link>
          </Button>
          <Button asChild size="sm" variant="outline">
            <Link href="/es/calculators">
              <Calculator className="h-3.5 w-3.5" />
              Calculadoras
            </Link>
          </Button>
        </div>

        <div className="border-t border-[var(--border)] pt-3 flex items-center justify-between text-xs text-[var(--muted-foreground)]">
          <Link
            href="/en"
            className="inline-flex items-center gap-1 hover:text-[var(--foreground)] transition-colors"
          >
            <ArrowLeft className="h-3.5 w-3.5" />
            Switch to English Home
          </Link>
          <Link
            href="/en/calculators"
            className="hover:text-[var(--foreground)] transition-colors"
          >
            EN Calculators
          </Link>
        </div>
      </div>
    </main>
  );
}
