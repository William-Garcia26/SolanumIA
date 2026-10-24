
import { useEffect, useRef, useState } from "react";
import type { ChangeEvent } from "react";
import { useNavigate } from "react-router-dom";
import { Camera, ImageUp, LoaderCircle, ScanLine, X } from "lucide-react";

import { Btn, Aviso } from "../components/layout/LovableLayout";
import { ConsentPanel } from "../components/analysis/ConsentPanel";
import { obtenerConsentimiento } from "../services/consentService";
import { analizarHoja } from "../services/analysisService";
import { sesionAnalisis } from "../services/analysisSession";

const MAX_SIZE = 8 * 1024 * 1024;

const ALLOWED_TYPES = [
    "image/jpeg",
    "image/png",
    "image/webp",
    ];

    export function AnalysisPage() {
    const navigate = useNavigate();

    const [consentOk, setConsentOk] = useState(
        () => obtenerConsentimiento().respondido,
    );

    const [file, setFile] = useState<File | null>(null);
    const [preview, setPreview] = useState("");
    const [error, setError] = useState("");
    const [analizando, setAnalizando] = useState(false);

    const cameraRef = useRef<HTMLInputElement>(null);
    const galleryRef = useRef<HTMLInputElement>(null);
    const abortRef = useRef<AbortController | null>(null);

    // Generar y liberar la URL temporal de la fotografía.
    useEffect(() => {
        if (!file) {
        setPreview("");
        return;
        }

        const url = URL.createObjectURL(file);
        setPreview(url);

        return () => URL.revokeObjectURL(url);
    }, [file]);

    // Cancelar cualquier análisis pendiente al salir de la página.
    useEffect(() => {
        return () => {
        abortRef.current?.abort();
        };
    }, []);

    function seleccionarImagen(event: ChangeEvent<HTMLInputElement>) {
        const imagen = event.target.files?.[0];

        event.target.value = "";

        if (!imagen || analizando) return;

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

        sesionAnalisis.limpiar();
        setFile(imagen);
    }

    function cancelar() {
        abortRef.current?.abort();
        abortRef.current = null;

        setAnalizando(false);
        setFile(null);
        setPreview("");
        setError("");

        sesionAnalisis.limpiar();
    }

    async function iniciarAnalisis() {
        if (!file || analizando) return;

        const archivoSeleccionado = file;
        const controller = new AbortController();

        abortRef.current = controller;
        setAnalizando(true);
        setError("");

        try {
        const resultado = await analizarHoja(
            archivoSeleccionado,
            controller.signal,
        );

        if (controller.signal.aborted) return;

        // Solo se conserva temporalmente en memoria.
        sesionAnalisis.guardar(resultado, archivoSeleccionado);

        // Mostrar la pantalla adaptada de Lovable.
        navigate("/resultados");
        } catch (err) {
        if (controller.signal.aborted) return;

        setError(
            err instanceof Error
            ? err.message
            : "Ocurrió un error durante la demostración.",
        );
        } finally {
        if (abortRef.current === controller) {
            abortRef.current = null;
            setAnalizando(false);
        }
        }
    }

    function cambiarPrivacidad() {
        cancelar();
        setConsentOk(false);
    }

    return (
        <section className="space-y-5">
        <h1 className="font-display text-3xl font-bold">
            Analizar una hoja
        </h1>

        {!consentOk ? (
            <ConsentPanel onDone={() => setConsentOk(true)} />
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
                    Utilice una fotografía clara de una sola hoja de tomate,
                    con buena iluminación.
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
                        setError(
                        "No se pudo abrir la imagen seleccionada.",
                        );
                    }}
                    />
                </div>

                <p className="text-sm text-muted-foreground">
                    Archivo: {file?.name}
                </p>

                <button
                    type="button"
                    onClick={iniciarAnalisis}
                    disabled={analizando}
                    className="inline-flex min-h-14 w-full items-center justify-center gap-3 rounded-2xl bg-primary px-6 text-lg font-bold text-primary-foreground disabled:cursor-not-allowed disabled:opacity-60"
                >
                    {analizando ? (
                    <>
                        <LoaderCircle className="h-6 w-6 animate-spin" />
                        Procesando demostración...
                    </>
                    ) : (
                    <>
                        <ScanLine className="h-6 w-6" />
                        Probar análisis (demo)
                    </>
                    )}
                </button>

                <Btn
                    type="button"
                    variant="outline"
                    className="w-full"
                    onClick={cancelar}
                >
                    <X className="h-5 w-5" />
                    {analizando
                    ? "Cancelar demostración"
                    : "Eliminar fotografía"}
                </Btn>

                <Aviso>
                    Esta es una simulación del flujo de análisis.
                    La fotografía no será evaluada por un modelo
                    de inteligencia artificial.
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
                Prototipo de demostración. SolanumIA todavía no genera
                diagnósticos agrícolas reales.
            </Aviso>

            <button
                type="button"
                className="text-sm font-semibold text-primary underline"
                onClick={cambiarPrivacidad}
            >
                Cambiar opciones de privacidad
            </button>
            </>
        )}
        </section>
    );
}
