
import { useState } from "react";

import { Btn } from "../layout/LovableLayout";

import {
    guardarConsentimiento,
} from "../../services/consentService";

import type { Consentimiento } from "../../types/analysis";

interface ConsentPanelProps {
    onDone: (consentimiento: Consentimiento) => void;
}

export function ConsentPanel({ onDone }: ConsentPanelProps) {
    const [error, setError] = useState("");

    function confirmar() {
        const consentimiento: Consentimiento = {
            guardarHistorial: false,
            guardarImagenes: false,
            respondido: true,
        };

        if (!guardarConsentimiento(consentimiento)) {
            setError(
                "No fue posible registrar sus opciones de privacidad."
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
                SolanumIA utiliza la fotografía seleccionada
                únicamente para demostrar el funcionamiento
                del análisis de hojas de tomate.
            </p>

            <div className="space-y-3 rounded-xl border border-border bg-muted/40 p-4">
                <p className="font-semibold">
                    ¿Cómo se utilizan sus datos?
                </p>

                <p className="text-sm text-muted-foreground">
                    La fotografía y el resultado de demostración
                    se mantienen temporalmente en memoria
                    mientras utiliza la aplicación.
                </p>

                <p className="text-sm text-muted-foreground">
                    Actualmente no se guarda un historial permanente
                    ni se almacenan fotografías en una base de datos.
                </p>

                <p className="text-sm text-muted-foreground">
                    Puede eliminar el resultado y la fotografía
                    temporal desde Configuración.
                </p>
            </div>

            <p className="text-sm text-muted-foreground">
                Esta demostración no genera diagnósticos agrícolas
                mediante inteligencia artificial.
            </p>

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
                Se registrará únicamente que respondió
                este aviso de privacidad en el navegador.
                Si se incorporan funciones de almacenamiento,
                será necesario solicitar una nueva autorización.
            </p>
        </section>
    );
}
