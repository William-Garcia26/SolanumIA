
import { useState } from "react";

import { Btn } from "../layout/LovableLayout";

import {
    guardarConsentimiento,
    obtenerConsentimiento,
} from "../../services/consentService";

import type { Consentimiento } from "../../types/analysis";

interface ConsentPanelProps {
    onDone: (consentimiento: Consentimiento) => void;
}

export function ConsentPanel({ onDone }: ConsentPanelProps) {
    const [historial, setHistorial] = useState(
        () => obtenerConsentimiento().guardarHistorial,
    );

    const [imagenes, setImagenes] = useState(
        () => obtenerConsentimiento().guardarImagenes,
    );

    const [error, setError] = useState("");

    function confirmar() {
        const consentimiento: Consentimiento = {
            guardarHistorial: historial,
            guardarImagenes: historial && imagenes,
            respondido: true,
        };

        if (!guardarConsentimiento(consentimiento)) {
            setError(
                "No fue posible guardar sus preferencias. Revise el almacenamiento del navegador.",
            );
            return;
        }

        setError("");
        onDone(consentimiento);
    }

    return (
        <section className="space-y-4 rounded-3xl border border-border bg-card p-5 shadow-soft">
            <h2 className="font-display text-xl font-bold">
                Antes de empezar: su privacidad
            </h2>

            <p className="text-muted-foreground">
                Usted decide si desea guardar sus resultados y
                fotografías en este dispositivo. Puede realizar
                un análisis sin guardar estos datos.
            </p>

            <label className="flex items-start gap-3 text-base">
                <input
                    type="checkbox"
                    className="mt-1 h-6 w-6 accent-primary"
                    checked={historial}
                    onChange={(e) => setHistorial(e.target.checked)}
                />

                <span>
                    <strong>Guardar historial</strong> de resultados,
                    incluyendo fecha y categoría.
                </span>
            </label>

            <label
                className={`flex items-start gap-3 text-base ${!historial ? "opacity-50" : ""
                    }`}
            >
                <input
                    type="checkbox"
                    disabled={!historial}
                    className="mt-1 h-6 w-6 accent-primary"
                    checked={historial && imagenes}
                    onChange={(e) => setImagenes(e.target.checked)}
                />

                <span>
                    <strong>Guardar también las fotografías</strong>
                    {" "}junto al historial.
                </span>
            </label>

            {error && (
                <p role="alert" className="text-sm text-tomato">
                    {error}
                </p>
            )}

            <Btn
                type="button"
                onClick={confirmar}
                className="w-full"
            >
                Confirmar mis opciones
            </Btn>

            <p className="text-xs text-muted-foreground">
                Sus preferencias se guardarán en este navegador.
                Podrá cambiarlas posteriormente.
            </p>
        </section>
    );
}
