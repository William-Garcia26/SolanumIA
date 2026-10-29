import type { ResultadoAnalisis } from "../../types/analysis";

interface MedidorProps {
    label: string;
    value: number;
    tone: "primary" | "tomato";
}

export function Medidor({ label, value, tone }: MedidorProps) {
  const porcentaje = Math.round(Math.max(0, Math.min(1, value)) * 100);

    return (
    <div>
        <div className="mb-1 flex justify-between text-sm font-semibold">
        <span>{label}</span>
        <span>{porcentaje}%</span>
        </div>

        <div className="h-3 overflow-hidden rounded-full bg-muted">
        <div
            className={`h-full rounded-full ${
            tone === "primary" ? "bg-primary" : "bg-tomato"
            }`}
            style={{ width: `${porcentaje}%` }}
        />
        </div>
    </div>
    );
}

export function Badge({ r }: { r: ResultadoAnalisis }) {
    const estilo = !r.concluyente
    ? "bg-warning/25 text-foreground"
    : r.categoria === "sana"
        ? "bg-secondary text-primary"
        : "bg-tomato/15 text-tomato";

    return (
        <span
        className={`inline-block rounded-full px-3 py-1 text-sm font-bold ${estilo}`}
        >
        {r.etiqueta}
        </span>
    );
}