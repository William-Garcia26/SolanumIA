import { useEffect } from "react";
import { Link } from "react-router-dom";

export function PendingPage({ title }: { title: string }) {
  useEffect(() => { document.title = `${title} · Pendiente | SolanumIA`; }, [title]);

  return (
    <section className="space-y-4 rounded-3xl border border-border bg-card p-6">
      <h1 className="font-display text-3xl font-bold">{title}</h1>
      <p className="font-semibold text-tomato">Pendiente de integración</p>
      <p>Esta pantalla todavía no está disponible. En esta fase solo está integrada la página de inicio; aún no se analizan fotografías ni se entregan diagnósticos.</p>
      <Link to="/" className="inline-flex min-h-14 items-center rounded-2xl bg-primary px-6 font-bold text-primary-foreground">Volver al inicio</Link>
    </section>
  );
}
