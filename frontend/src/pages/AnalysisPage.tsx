
import { useEffect, useRef, useState } from "react";
import type { ChangeEvent } from "react";
import { Camera, ImageUp, X } from "lucide-react";

import { Btn, Aviso } from "../components/layout/LovableLayout";
import { ConsentPanel } from "../components/analysis/ConsentPanel";
import { obtenerConsentimiento } from "../services/consentService";

const MAX_SIZE = 8 * 1024 * 1024;

const ALLOWED_TYPES = [
    "image/jpeg",
    "image/png",
    "image/webp",
];

export function AnalysisPage() {
    const [consentOk, setConsentOk] = useState(
        () => obtenerConsentimiento().respondido,
    );

    const [file, setFile] = useState<File | null>(null);
    const [preview, setPreview] = useState("");
    const [error, setError] = useState("");

    const cameraRef = useRef<HTMLInputElement>(null);
    const galleryRef = useRef<HTMLInputElement>(null);

    useEffect(() => {
        if (!file) {
            setPreview("");
            return;
        }

        const url = URL.createObjectURL(file);
        setPreview(url);

        return () => URL.revokeObjectURL(url);
    }, [file]);

    function seleccionarImagen(
        event: ChangeEvent<HTMLInputElement>,
    ) {
        const imagen = event.target.files?.[0];

        event.target.value = "";

        if (!imagen) return;

        setError("");

        if (!ALLOWED_TYPES.includes(imagen.type)) {
            setError("Seleccione una fotografía JPG, PNG o WEBP.");
            return;
        }

        if (imagen.size > MAX_SIZE) {
            setError("La fotografía no debe superar los 8 MB.");
            return;
        }

        if (imagen.size < 10 * 1024) {
            setError("La fotografía es demasiado pequeña.");
            return;
        }

        setFile(imagen);
    }

    function cancelar() {
        setFile(null);
        setPreview("");
        setError("");
    }

    return (
        <section className="space-y-5">
            <h1 className="font-display text-3xl font-bold">
                Analizar una hoja
            </h1>

            {!consentOk ? (
                <ConsentPanel
                    onDone={() => setConsentOk(true)}
                />
            ) : (
                <>
                    <input
                        ref={cameraRef}
                        type="file"
                        accept="image/jpeg,image/png,image/webp"
                        capture="environment"
                        className="hidden"
                        aria-label="Tomar fotografía"
                        onChange={seleccionarImagen}
                    />

                    <input
                        ref={galleryRef}
                        type="file"
                        accept="image/jpeg,image/png,image/webp"
                        className="hidden"
                        aria-label="Cargar fotografía"
                        onChange={seleccionarImagen}
                    />

                    {!preview ? (
                        <div className="grid gap-3 rounded-3xl border-2 border-dashed border-primary/40 bg-secondary/50 p-6 text-center">
                            <p className="text-muted-foreground">
                                Utilice una fotografía clara de una sola
                                hoja de tomate, con buena iluminación.
                            </p>

                            <Btn
                                type="button"
                                onClick={() => cameraRef.current?.click()}
                            >
                                <Camera className="h-6 w-6" />
                                Tomar foto
                            </Btn>

                            <Btn
                                type="button"
                                variant="outline"
                                onClick={() => galleryRef.current?.click()}
                            >
                                <ImageUp className="h-6 w-6" />
                                Cargar desde galería
                            </Btn>

                            <p className="text-xs text-muted-foreground">
                                JPG, PNG o WEBP · máximo 8 MB
                            </p>
                        </div>
                    ) : (
                        <div className="space-y-4">
                            <div className="overflow-hidden rounded-3xl border border-border bg-card">
                                <img
                                    src={preview}
                                    alt="Vista previa de la hoja seleccionada"
                                    className="max-h-96 w-full object-contain"
                                    onError={() => {
                                        cancelar();
                                        setError("No se pudo abrir la imagen seleccionada.");
                                    }}
                                />
                            </div>

                            <p className="text-sm text-muted-foreground">
                                Archivo: {file?.name}
                            </p>

                            <Btn
                                type="button"
                                variant="outline"
                                className="w-full"
                                onClick={cancelar}
                            >
                                <X className="h-5 w-5" />
                                Eliminar fotografía
                            </Btn>

                            <Aviso>
                                La fotografía está lista para la siguiente
                                etapa. El análisis con IA todavía no está
                                conectado.
                            </Aviso>
                        </div>
                    )}

                    {error && (
                        <p
                            role="alert"
                            className="rounded-2xl bg-tomato/15 p-4 text-tomato"
                        >
                            {error}
                        </p>
                    )}

                    <Aviso>
                        Prototipo de demostración. El sistema todavía
                        no analiza fotografías ni genera diagnósticos.
                    </Aviso>

                    <button
                        type="button"
                        className="text-sm font-semibold text-primary underline"
                        onClick={() => setConsentOk(false)}
                    >
                        Cambiar opciones de privacidad
                    </button>
                </>
            )}
        </section>
    );
}
