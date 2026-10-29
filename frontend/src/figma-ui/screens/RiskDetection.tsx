
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  AlertTriangle,
  CalendarClock,
  CircleCheck,
  FileImage,
  FileSearch,
  Image as ImageIcon,
  RotateCcw,
  ShieldCheck,
} from "lucide-react";

import { sesionAnalisis } from "../../services/analysisSession";

export default function Results() {
  const [sesion] = useState(() => sesionAnalisis.obtener());
  const [imagenUrl, setImagenUrl] = useState<string | null>(null);
  const [imageError, setImageError] = useState(false);

  useEffect(() => {
    if (!sesion?.archivo) {
      return;
    }

    try {
      const url = URL.createObjectURL(sesion.archivo);
      setImagenUrl(url);
      return () => URL.revokeObjectURL(url);
    } catch {
      setImageError(true);
    }
  }, [sesion]);

  // No existe un resultado disponible en la sesión.
  if (!sesion) {
    return (
      <section className="space-y-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-800">
            Resultados de análisis
          </h1>
          <p className="mt-1 text-gray-600">
            Consulta el resultado de tu última demostración.
          </p>
        </div>

        <div className="rounded-xl border border-gray-200 bg-white p-5 text-center sm:p-10">
          <FileSearch className="mx-auto mb-4 h-12 w-12 text-gray-400" />

          <h2 className="text-xl font-semibold text-gray-800">
            No hay resultados disponibles
          </h2>

          <p className="mt-2 text-gray-600">
            Primero selecciona una fotografía para realizar
            una demostración del análisis. Si ya hiciste una,
            sus datos temporales se eliminan al recargar o cerrar esta pestaña.
          </p>

          <Link
            to="/dashboard/crops"
            className="mt-6 inline-flex items-center gap-2 rounded-lg bg-[#2E7D32] px-5 py-3 font-medium text-white hover:bg-[#256628]"
          >
            <ImageIcon className="h-5 w-5" />
            Analizar hoja
          </Link>
        </div>
      </section>
    );
  }

  const { resultado, archivo } = sesion;

  const fecha = new Date(resultado.fecha).toLocaleString(
    "es-NI"
  );

  return (
    <section className="space-y-6">
      {/* Encabezado */}
      <div>
        <h1 className="text-2xl font-bold text-gray-800">
          Resultados de análisis
        </h1>

        <p className="mt-1 text-gray-600">
          Consulta la información de tu última demostración
          con una fotografía de hoja de tomate.
        </p>
      </div>

      {/* Aviso de demostración */}
      <div className="flex items-start gap-3 rounded-xl border border-amber-200 bg-amber-50 p-5">
        <AlertTriangle className="mt-0.5 h-6 w-6 shrink-0 text-amber-600" />

        <div>
          <h2 className="font-semibold text-amber-900">
            Resultado de demostración
          </h2>

          <p className="mt-1 text-sm text-amber-800">
            La fotografía no ha sido evaluada por un modelo
            de inteligencia artificial. Esta pantalla muestra
            únicamente el funcionamiento del prototipo.
          </p>
        </div>
      </div>

      {/* Tarjetas informativas con el diseño de Hilary */}
      <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
        <div className="rounded-xl border border-gray-200 bg-white p-4 sm:p-6">
          <div className="mb-4 flex h-12 w-12 items-center justify-center rounded-lg bg-green-100">
            <CircleCheck className="h-6 w-6 text-green-700" />
          </div>

          <p className="text-sm text-gray-600">
            Estado del proceso
          </p>

          <p className="mt-2 text-lg font-bold text-gray-800">
            Demostración completada
          </p>
        </div>

        <div className="rounded-xl border border-gray-200 bg-white p-4 sm:p-6">
          <div className="mb-4 flex h-12 w-12 items-center justify-center rounded-lg bg-blue-100">
            <FileImage className="h-6 w-6 text-blue-700" />
          </div>

          <p className="text-sm text-gray-600">
            Fotografía seleccionada
          </p>

          <p className="mt-2 text-lg font-bold text-gray-800">
            1 imagen
          </p>
        </div>

        <div className="rounded-xl border border-gray-200 bg-white p-4 sm:p-6">
          <div className="mb-4 flex h-12 w-12 items-center justify-center rounded-lg bg-amber-100">
            <ShieldCheck className="h-6 w-6 text-amber-700" />
          </div>

          <p className="text-sm text-gray-600">
            Evaluación del modelo
          </p>

          <p className="mt-2 text-lg font-bold text-gray-800">
            No realizada
          </p>
        </div>
      </div>

      {/* Fotografía e información del análisis */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <div className="rounded-xl border border-gray-200 bg-white p-4 sm:p-6">
          <div className="mb-4 flex items-center gap-3">
            <ImageIcon className="h-6 w-6 text-[#2E7D32]" />

            <h2 className="text-lg font-semibold text-gray-800">
              Fotografía de la demostración
            </h2>
          </div>

          {imageError ? (
            <p role="status" className="rounded-lg bg-gray-50 p-4 text-sm text-gray-700">
              No se pudo mostrar la fotografía. La información de la demostración
              sigue disponible. Puedes seleccionar otra hoja para volver a probar.
            </p>
          ) : imagenUrl && (
            <div className="overflow-hidden rounded-xl border border-gray-200 bg-gray-50">
              <img
                src={imagenUrl}
                alt="Fotografía utilizada en la demostración"
                className="h-56 w-full object-contain sm:h-80"
                onError={() => setImageError(true)}
              />
            </div>
          )}

          <p className="mt-4 break-all text-sm text-gray-600">
            <strong>Archivo:</strong> {archivo.name}
          </p>
        </div>

        <div className="rounded-xl border border-gray-200 bg-white p-4 sm:p-6">
          <div className="mb-5 flex items-center gap-3">
            <FileSearch className="h-6 w-6 text-[#2E7D32]" />

            <h2 className="text-lg font-semibold text-gray-800">
              Información del resultado
            </h2>
          </div>

          <div className="space-y-5">
            <div>
              <p className="text-sm text-gray-500">
                Tipo de análisis
              </p>

              <p className="mt-1 font-semibold text-gray-800">
                Simulación del flujo de análisis
              </p>
            </div>

            <div>
              <p className="text-sm text-gray-500">
                Diagnóstico agrícola
              </p>

              <p className="mt-1 font-semibold text-amber-700">
                No disponible
              </p>
            </div>

            <div>
              <p className="text-sm text-gray-500">
                Fecha de la demostración
              </p>

              <p className="mt-1 flex items-start gap-2 font-medium text-gray-800">
                <CalendarClock aria-hidden="true" className="h-5 w-5 shrink-0 text-gray-500" />
                <time dateTime={resultado.fecha} className="min-w-0">{fecha}</time>
              </p>
            </div>
          </div>

          <div className="mt-6 rounded-lg bg-gray-50 p-4">
            <p className="text-sm text-gray-700">
              <strong>Importante:</strong> todavía no se
              identifican enfermedades, deficiencias
              nutricionales ni niveles de gravedad a partir
              de la fotografía.
            </p>
          </div>
        </div>
      </div>

      {/* Orientación */}
      <div className="rounded-xl border border-blue-200 bg-blue-50 p-5">
        <div className="flex items-start gap-3">
          <ShieldCheck className="mt-0.5 h-6 w-6 shrink-0 text-blue-700" />

          <div>
            <h2 className="font-semibold text-blue-900">
              Orientación para el usuario
            </h2>

            <p className="mt-2 text-sm text-blue-800">
              SolanumIA todavía no genera diagnósticos
              agrícolas reales. Si observas síntomas de
              enfermedad o daños en tus cultivos, consulta
              con un técnico o ingeniero agrónomo antes
              de aplicar tratamientos.
            </p>
          </div>
        </div>
      </div>

      {/* Nueva demostración */}
      <Link
        to="/dashboard/crops"
        className="flex w-full items-center justify-center gap-2 rounded-lg bg-[#2E7D32] px-5 py-3 font-semibold text-white hover:bg-[#256628]"
      >
        <RotateCcw className="h-5 w-5" />
        Analizar otra hoja
      </Link>
    </section>
  );
}
