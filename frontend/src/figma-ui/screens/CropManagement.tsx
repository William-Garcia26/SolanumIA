
import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";

import {
  AlertTriangle,
  Camera,
  CircleCheck,
  FileImage,
  FlaskConical,
  ImagePlus,
  Leaf,
  LoaderCircle,
  RotateCcw,
  ScanSearch,
  Upload,
  X,
} from "lucide-react";

import { ConsentPanel } from "../../components/analysis/ConsentPanel";

import {
  consentimientoInicial,
  guardarConsentimiento,
  obtenerConsentimiento,
} from "../../services/consentService";

import { analizarHoja } from "../../services/analysisService";

import {
  enviarFotografiaApi,
  ErrorAnalisisApi,
} from "../../services/analysisApi";

import { sesionAnalisis } from "../../services/analysisSession";

// Tamaños permitidos para fotografías.
const MAX_SIZE = 8 * 1024 * 1024;
const MIN_SIZE = 10 * 1024;

// Formatos admitidos en el prototipo.
const ALLOWED_TYPES = [
  "image/jpeg",
  "image/png",
  "image/webp",
];

// La API actual solo admite JPEG y PNG.
const API_TYPES = [
  "image/jpeg",
  "image/png",
];

type ModoProceso = "demo" | "api" | null;

export default function AnalyzeLeaf() {
  const navigate = useNavigate();

  const cameraRef = useRef<HTMLInputElement>(null);
  const galleryRef = useRef<HTMLInputElement>(null);
  const abortRef = useRef<AbortController | null>(null);

  // Estado del consentimiento.
  const [consentOk, setConsentOk] = useState(() => {
    const pendiente = localStorage.getItem(
      "solanumia_privacidad_pendiente"
    );

    return (
      obtenerConsentimiento().respondido &&
      pendiente !== "true"
    );
  });

  // Estado de la fotografía.
  const [selectedImage, setSelectedImage] = useState<File | null>(
    null
  );

  const [preview, setPreview] = useState("");

  // Estado del procesamiento.
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [modoProceso, setModoProceso] = useState<ModoProceso>(
    null
  );

  // Mensajes para el usuario.
  const [error, setError] = useState("");
  const [apiMensaje, setApiMensaje] = useState("");

  // Crear la vista previa de la fotografía.
  useEffect(() => {
    if (!selectedImage) {
      setPreview("");
      return;
    }

    const url = URL.createObjectURL(selectedImage);

    setPreview(url);

    return () => {
      URL.revokeObjectURL(url);
    };
  }, [selectedImage]);

  // Cancelar solicitudes al salir de esta pantalla.
  useEffect(() => {
    return () => {
      abortRef.current?.abort();
    };
  }, []);

  // Validar la fotografía seleccionada.
  function handleImage(file?: File) {
    if (!file || isAnalyzing || !consentOk) {
      return;
    }

    setError("");
    setApiMensaje("");

    if (!ALLOWED_TYPES.includes(file.type)) {
      setError(
        "Selecciona una fotografía JPG, PNG o WEBP."
      );
      return;
    }

    if (file.size > MAX_SIZE) {
      setError(
        "La fotografía no debe superar los 8 MB."
      );
      return;
    }

    if (file.size < MIN_SIZE) {
      setError(
        "La fotografía es demasiado pequeña."
      );
      return;
    }

    // Limpiar cualquier resultado anterior.
    sesionAnalisis.limpiar();

    setSelectedImage(file);
  }

  // Eliminar la fotografía y cancelar procesos.
  function clearImage() {
    abortRef.current?.abort();
    abortRef.current = null;

    setIsAnalyzing(false);
    setModoProceso(null);

    setSelectedImage(null);
    setPreview("");

    setError("");
    setApiMensaje("");

    sesionAnalisis.limpiar();

    if (cameraRef.current) {
      cameraRef.current.value = "";
    }

    if (galleryRef.current) {
      galleryRef.current.value = "";
    }
  }

  // Análisis de demostración.
  async function handleAnalyze() {
    if (!selectedImage || isAnalyzing || !consentOk) {
      return;
    }

    const file = selectedImage;
    const controller = new AbortController();

    abortRef.current = controller;

    setIsAnalyzing(true);
    setModoProceso("demo");

    setError("");
    setApiMensaje("");

    try {
      const resultado = await analizarHoja(
        file,
        controller.signal
      );

      if (controller.signal.aborted) {
        return;
      }

      // Conservar temporalmente el resultado demo.
      sesionAnalisis.guardar(resultado, file);

      navigate("/dashboard/risks");
    } catch (err) {
      if (controller.signal.aborted) {
        return;
      }

      setError(
        err instanceof Error
          ? err.message
          : "Ocurrió un error durante la demostración."
      );
    } finally {
      if (abortRef.current === controller) {
        abortRef.current = null;
        setIsAnalyzing(false);
        setModoProceso(null);
      }
    }
  }

  // Probar la conexión con el backend FastAPI.
  async function handleApi() {
    if (!selectedImage || isAnalyzing || !consentOk) {
      return;
    }

    // El backend solo admite JPG y PNG.
    if (!API_TYPES.includes(selectedImage.type)) {
      setError(
        "La API solamente acepta fotografías JPG o PNG."
      );
      setApiMensaje("");
      return;
    }

    const file = selectedImage;
    const controller = new AbortController();

    abortRef.current = controller;

    setIsAnalyzing(true);
    setModoProceso("api");

    setError("");
    setApiMensaje("");

    try {
      await enviarFotografiaApi(
        file,
        controller.signal
      );

      if (controller.signal.aborted) {
        return;
      }

      // Todavía no presentamos una respuesta de IA real.
      setApiMensaje(
        "El servidor respondió a la solicitud. " +
        "La presentación de resultados reales " +
        "se integrará cuando el modelo esté disponible."
      );
    } catch (err) {
      if (controller.signal.aborted) {
        return;
      }

      if (
        err instanceof ErrorAnalisisApi &&
        err.status === 503
      ) {
        // Respuesta esperada del backend actual.
        setApiMensaje(
          "Conexión realizada con FastAPI. " +
          "La fotografía fue recibida, pero el análisis " +
          "mediante inteligencia artificial todavía " +
          "no está disponible (503)."
        );
      } else {
        setError(
          err instanceof Error
            ? err.message
            : "Ocurrió un error al contactar con la API."
        );
      }
    } finally {
      if (abortRef.current === controller) {
        abortRef.current = null;
        setIsAnalyzing(false);
        setModoProceso(null);
      }
    }
  }

  // Revocar el consentimiento actual.
  function cambiarPrivacidad() {
    if (!guardarConsentimiento(consentimientoInicial)) {
      setError(
        "No fue posible actualizar la privacidad. " +
        "Inténtalo nuevamente."
      );
      return;
    }

    clearImage();
    setConsentOk(false);
  }

  return (
    <section className="space-y-6">
      {/* Encabezado */}
      <div>
        <h1 className="text-2xl font-bold text-gray-800">
          Analizar hoja
        </h1>

        <p className="mt-1 text-gray-600">
          Selecciona una fotografía de una hoja de tomate
          para probar el análisis de demostración o
          la conexión con el backend de SolanumIA.
        </p>
      </div>

      {/* Consentimiento */}
      {!consentOk ? (
        <div className="rounded-xl border border-gray-200 bg-white p-6">
          <ConsentPanel
            onDone={() => {
              localStorage.removeItem(
                "solanumia_privacidad_pendiente"
              );

              setConsentOk(true);
            }}
          />
        </div>
      ) : (
        <>
          {/* Entrada de cámara */}
          <input
            ref={cameraRef}
            type="file"
            accept="image/jpeg,image/png,image/webp"
            capture="environment"
            className="hidden"
            aria-label="Tomar fotografía"
            onChange={(event) => {
              handleImage(event.target.files?.[0]);
              event.target.value = "";
            }}
          />

          {/* Entrada de galería */}
          <input
            ref={galleryRef}
            type="file"
            accept="image/jpeg,image/png,image/webp"
            className="hidden"
            aria-label="Cargar fotografía"
            onChange={(event) => {
              handleImage(event.target.files?.[0]);
              event.target.value = "";
            }}
          />

          <div className="grid grid-cols-1 gap-6 lg:grid-cols-5">
            {/* Panel principal */}
            <div className="rounded-xl border border-gray-200 bg-white p-6 lg:col-span-3">
              <div className="mb-5 flex items-center gap-3">
                <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-green-100">
                  <ImagePlus className="h-5 w-5 text-[#2E7D32]" />
                </div>

                <div>
                  <h2 className="text-lg font-semibold text-gray-800">
                    Fotografía de la hoja
                  </h2>

                  <p className="text-sm text-gray-500">
                    Selecciona una imagen para comenzar.
                  </p>
                </div>
              </div>

              {/* Área de selección */}
              {!preview ? (
                <div
                  onDragOver={(event) => {
                    event.preventDefault();
                  }}
                  onDrop={(event) => {
                    event.preventDefault();

                    handleImage(
                      event.dataTransfer.files?.[0]
                    );
                  }}
                  className="flex min-h-[300px] flex-col items-center justify-center rounded-xl border-2 border-dashed border-gray-300 p-8 text-center transition-colors hover:border-[#2E7D32] hover:bg-green-50/50"
                >
                  <div className="mb-4 flex h-16 w-16 items-center justify-center rounded-2xl bg-green-50">
                    <Upload className="h-8 w-8 text-[#2E7D32]" />
                  </div>

                  <h3 className="font-semibold text-gray-800">
                    Arrastra tu fotografía aquí
                  </h3>

                  <p className="mt-2 text-sm text-gray-500">
                    O selecciona una opción:
                  </p>

                  <div className="mt-5 flex flex-wrap justify-center gap-3">
                    <button
                      type="button"
                      onClick={() => {
                        galleryRef.current?.click();
                      }}
                      className="rounded-lg bg-[#2E7D32] px-4 py-3 font-medium text-white hover:bg-[#256628]"
                    >
                      Seleccionar fotografía
                    </button>

                    <button
                      type="button"
                      onClick={() => {
                        cameraRef.current?.click();
                      }}
                      className="flex items-center gap-2 rounded-lg border border-gray-300 px-4 py-3 font-medium text-gray-700 hover:bg-gray-50"
                    >
                      <Camera className="h-5 w-5" />
                      Tomar foto
                    </button>
                  </div>

                  <p className="mt-4 text-xs text-gray-500">
                    JPG, PNG o WEBP · Máximo 8 MB
                  </p>
                </div>
              ) : (
                /* Vista previa */
                <div className="space-y-4">
                  <div className="relative overflow-hidden rounded-xl border border-gray-200 bg-gray-50">
                    <img
                      src={preview}
                      alt="Vista previa de la hoja de tomate seleccionada"
                      className="h-[320px] w-full object-contain"
                      onError={() => {
                        clearImage();

                        setError(
                          "No se pudo abrir la imagen seleccionada."
                        );
                      }}
                    />

                    <button
                      type="button"
                      onClick={clearImage}
                      aria-label="Eliminar imagen"
                      className="absolute right-3 top-3 flex h-9 w-9 items-center justify-center rounded-lg border border-gray-200 bg-white text-gray-600 hover:text-red-600"
                    >
                      <X className="h-5 w-5" />
                    </button>
                  </div>

                  <div className="flex items-center gap-3 rounded-lg border border-gray-100 bg-gray-50 p-3">
                    <FileImage className="h-5 w-5 shrink-0 text-[#2E7D32]" />

                    <p className="min-w-0 flex-1 truncate text-sm text-gray-700">
                      {selectedImage?.name}
                    </p>

                    <CircleCheck className="h-5 w-5 shrink-0 text-green-600" />
                  </div>

                  <button
                    type="button"
                    disabled={isAnalyzing}
                    onClick={() => {
                      galleryRef.current?.click();
                    }}
                    className="flex w-full items-center justify-center gap-2 rounded-lg border border-gray-200 px-4 py-2.5 font-medium text-gray-700 hover:bg-gray-50 disabled:opacity-50"
                  >
                    <RotateCcw className="h-4 w-4" />
                    Cambiar fotografía
                  </button>
                </div>
              )}

              {/* Mensaje de error */}
              {error && (
                <p
                  role="alert"
                  className="mt-4 rounded-lg bg-red-50 p-3 text-sm text-red-700"
                >
                  {error}
                </p>
              )}

              {/* Mensaje informativo de la API */}
              {apiMensaje && (
                <div
                  role="status"
                  className="mt-4 flex items-start gap-3 rounded-lg border border-amber-200 bg-amber-50 p-4"
                >
                  <AlertTriangle className="mt-0.5 h-5 w-5 shrink-0 text-amber-700" />

                  <p className="text-sm text-amber-900">
                    {apiMensaje}
                  </p>
                </div>
              )}

              {/* Acciones de análisis */}
              <div className="mt-5 border-t border-gray-100 pt-5">
                {/* Botón de demostración */}
                <button
                  type="button"
                  onClick={handleAnalyze}
                  disabled={!selectedImage || isAnalyzing}
                  className="flex w-full items-center justify-center gap-2 rounded-lg bg-[#2E7D32] px-4 py-3 font-semibold text-white transition-colors hover:bg-[#256628] disabled:cursor-not-allowed disabled:bg-gray-300"
                >
                  {isAnalyzing && modoProceso === "demo" ? (
                    <>
                      <LoaderCircle className="h-5 w-5 animate-spin" />
                      Procesando demostración...
                    </>
                  ) : (
                    <>
                      <ScanSearch className="h-5 w-5" />
                      Probar análisis (demo)
                    </>
                  )}
                </button>

                <div
                  id="aviso-envio-fotografia"
                  className="mt-4 space-y-2 rounded-lg border border-blue-200 bg-blue-50 p-4 text-sm text-blue-900"
                >
                  <h3 className="font-semibold">
                    Envío de fotografía al servidor
                  </h3>

                  <p>
                    Al pulsar «Probar conexión con API», enviarás
                    el archivo original de la fotografía, su nombre
                    y tipo al servidor de SolanumIA para validar
                    su formato, tamaño y contenido. Seleccionarla
                    o usar la demostración no la envía.
                  </p>

                  <p>
                    Actualmente no se guarda un historial permanente
                    ni se almacenan fotografías en una base de datos.
                    Cancelar el envío o eliminar la fotografía del navegador
                    no revierte una transferencia ya realizada.
                  </p>
                </div>

                {/* Botón de conexión con FastAPI */}
                <button
                  type="button"
                  onClick={handleApi}
                  aria-describedby="aviso-envio-fotografia"
                  disabled={!selectedImage || isAnalyzing}
                  className="mt-3 flex w-full items-center justify-center gap-2 rounded-lg border border-[#2E7D32] px-4 py-3 font-semibold text-[#2E7D32] transition-colors hover:bg-green-50 disabled:cursor-not-allowed disabled:opacity-50"
                >
                  {isAnalyzing && modoProceso === "api" ? (
                    <>
                      <LoaderCircle className="h-5 w-5 animate-spin" />
                      Conectando con API...
                    </>
                  ) : (
                    <>
                      <ScanSearch className="h-5 w-5" />
                      Probar conexión con API
                    </>
                  )}
                </button>

                {/* Cancelar o eliminar fotografía */}
                {selectedImage && (
                  <button
                    type="button"
                    onClick={clearImage}
                    className="mt-3 w-full rounded-lg border border-gray-300 px-4 py-2.5 text-sm font-medium text-gray-700 hover:bg-gray-50"
                  >
                    {isAnalyzing
                      ? "Cancelar proceso"
                      : "Eliminar fotografía"}
                  </button>
                )}

                <p className="mt-3 text-center text-xs text-gray-500">
                  El modo demostración no utiliza inteligencia
                  artificial. La conexión con FastAPI permite
                  probar el envío de fotografías, pero todavía
                  no genera diagnósticos agrícolas reales.
                </p>
              </div>
            </div>

            {/* Panel informativo de Hilary */}
            <div className="space-y-6 lg:col-span-2">
              {/* Funciones futuras */}
              <div className="rounded-xl border border-gray-200 bg-white p-6">
                <h2 className="mb-4 text-lg font-semibold text-gray-800">
                  Posibles funciones futuras
                </h2>

                <div className="space-y-5">
                  <div className="flex items-start gap-3">
                    <ScanSearch className="h-6 w-6 shrink-0 text-red-600" />

                    <div>
                      <h3 className="font-medium text-gray-800">
                        Enfermedades foliares
                      </h3>

                      <p className="mt-1 text-sm text-gray-500">
                        Identificación orientativa de patrones
                        incluidos en un futuro modelo validado.
                      </p>
                    </div>
                  </div>

                  <div className="flex items-start gap-3">
                    <FlaskConical className="h-6 w-6 shrink-0 text-orange-600" />

                    <div>
                      <h3 className="font-medium text-gray-800">
                        Deficiencias nutricionales
                      </h3>

                      <p className="mt-1 text-sm text-gray-500">
                        Esta capacidad dependerá de los datos
                        y categorías disponibles para el modelo.
                      </p>
                    </div>
                  </div>

                  <div className="flex items-start gap-3">
                    <Leaf className="h-6 w-6 shrink-0 text-[#2E7D32]" />

                    <div>
                      <h3 className="font-medium text-gray-800">
                        Hojas saludables
                      </h3>

                      <p className="mt-1 text-sm text-gray-500">
                        Clasificación futura cuando esta categoría
                        esté disponible y validada.
                      </p>
                    </div>
                  </div>
                </div>
              </div>

              {/* Consejos */}
              <div className="rounded-xl border border-gray-200 bg-white p-6">
                <h2 className="mb-4 text-lg font-semibold text-gray-800">
                  Consejos para la fotografía
                </h2>

                <div className="space-y-3">
                  {[
                    "Asegúrate de que la hoja esté enfocada.",
                    "Utiliza luz natural y evita sombras fuertes.",
                    "Incluye la hoja completa en la imagen.",
                    "Evita fondos que oculten los detalles.",
                  ].map((tip) => (
                    <div
                      key={tip}
                      className="flex items-start gap-2"
                    >
                      <CircleCheck className="mt-0.5 h-4 w-4 shrink-0 text-[#2E7D32]" />

                      <p className="text-sm text-gray-600">
                        {tip}
                      </p>
                    </div>
                  ))}
                </div>
              </div>

              {/* Aviso del prototipo */}
              <div className="flex items-start gap-3 rounded-xl border border-amber-200 bg-amber-50 p-4">
                <AlertTriangle className="mt-0.5 h-5 w-5 shrink-0 text-amber-600" />

                <p className="text-xs text-gray-700">
                  SolanumIA es un prototipo de demostración.
                  Todavía no genera diagnósticos agrícolas reales.
                  No tomes decisiones de tratamiento basadas
                  en esta simulación.
                </p>
              </div>

              {/* Privacidad */}
              <button
                type="button"
                onClick={cambiarPrivacidad}
                className="text-sm font-semibold text-[#2E7D32] underline"
              >
                Cambiar opciones de privacidad
              </button>
            </div>
          </div>
        </>
      )}
    </section>
  );
}
