import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { AlertTriangle } from "lucide-react";
import { Badge, Medidor } from "../components/results/ResultCard";
import { sesionAnalisis } from "../services/analysisSession";

    export default function ResultsPage() {
    const [sesion] = useState(() => sesionAnalisis.obtener());
    const [imagenUrl, setImagenUrl] = useState<string | null>(null);

    useEffect(() => {
        if (!sesion?.archivo) {
        return;
        }

        const url = URL.createObjectURL(sesion.archivo);
        setImagenUrl(url);

        return () => {
        URL.revokeObjectURL(url);
        };
    }, [sesion]);

    if (!sesion) {
        return (
        <main className="mx-auto max-w-4xl space-y-5 px-4 py-12 text-center">
            <h1 className="font-display text-3xl font-bold">
            Resultado del análisis
            </h1>

            <p className="text-lg text-muted-foreground">
            Aún no hay un resultado para mostrar.
            </p>

            <Link
            to="/analizar"
            className="inline-flex min-h-14 items-center justify-center rounded-2xl bg-primary px-6 text-lg font-bold text-primary-foreground"
            >
            Seleccionar una fotografía
            </Link>
        </main>
        );
    }

    const r = sesion.resultado;

    return (
        <main className="mx-auto max-w-6xl space-y-5 px-4 py-10">
        <h1 className="font-display text-3xl font-bold">
            Resultado del análisis
        </h1>

        <div className="grid gap-5 md:grid-cols-2">
            {imagenUrl && (
            <img
                src={imagenUrl}
                alt="Fotografía seleccionada para la demostración"
                className="max-h-96 w-full rounded-3xl border border-border object-contain"
            />
            )}

            <section className="space-y-5 rounded-3xl border border-border bg-card p-5">
            <span className="text-xs font-bold uppercase text-tomato">
                Datos de demostración
            </span>

            <div className="space-y-2">
                <p className="text-sm text-muted-foreground">
                Estado del análisis
                </p>

                <Badge r={r} />
            </div>

            {!r.concluyente && (
                <div className="flex gap-3 rounded-2xl bg-warning/20 p-4">
                <AlertTriangle className="h-6 w-6 shrink-0" />

                <p>
                    No se ha realizado un diagnóstico real.
                    Esta pantalla demuestra cómo se presentarían
                    los resultados cuando el modelo de IA esté conectado.
                </p>
                </div>
            )}

            <Medidor
                label="Nivel de confianza (demo)"
                value={r.confianza}
                tone="primary"
            />

            <Medidor
                label="Incertidumbre (demo)"
                value={r.incertidumbre}
                tone="tomato"
            />

            <p className="text-sm text-muted-foreground">
                {new Date(r.fecha).toLocaleString("es-NI")}
            </p>
            </section>
        </div>

        <div className="space-y-4">
            <div className="rounded-2xl border border-border bg-muted/40 p-4">
            <p>
                <strong>Este resultado no es un diagnóstico agrícola.</strong>{" "}
                La fotografía todavía no ha sido evaluada por inteligencia
                artificial. Ante posibles daños en el cultivo, consulta
                con un técnico o ingeniero agrónomo.
            </p>
            </div>

            <Link
            to="/analizar"
            className="inline-flex min-h-14 w-full items-center justify-center rounded-2xl bg-primary px-6 text-lg font-bold text-primary-foreground"
            >
            Analizar otra hoja
            </Link>
        </div>
        </main>
    );
}