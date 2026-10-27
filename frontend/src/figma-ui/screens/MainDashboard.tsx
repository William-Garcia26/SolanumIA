
import { useState } from "react";
import { Link } from "react-router-dom";
import {
  ArrowRight,
  CalendarClock,
  ChartNoAxesCombined,
  CircleCheck,
  ClipboardList,
  FileImage,
  Leaf,
  ScanSearch,
  ShieldCheck,
  Sprout,
} from "lucide-react";

import { sesionAnalisis } from "../../services/analysisSession";

export default function MainDashboard() {
  const [sesion] = useState(() => sesionAnalisis.obtener());

  const fecha = sesion
    ? new Date(sesion.resultado.fecha).toLocaleString("es-NI")
    : null;

  const tarjetas = [
    {
      titulo: "Fotografías en la sesión",
      valor: sesion ? "1" : "0",
      descripcion: "Solo se conserva la última fotografía.",
      icono: FileImage,
      fondo: "bg-blue-100",
      color: "text-blue-700",
    },
    {
      titulo: "Última demostración",
      valor: sesion ? "Completada" : "Pendiente",
      descripcion: "Prueba del flujo de análisis.",
      icono: CircleCheck,
      fondo: "bg-green-100",
      color: "text-green-700",
    },
    {
      titulo: "Diagnósticos por IA",
      valor: "No disponibles",
      descripcion: "Modelo pendiente de integración.",
      icono: ScanSearch,
      fondo: "bg-amber-100",
      color: "text-amber-700",
    },
    {
      titulo: "Historial guardado",
      valor: "No disponible",
      descripcion: "Todavía no existe un historial permanente.",
      icono: ClipboardList,
      fondo: "bg-gray-100",
      color: "text-gray-700",
    },
  ];

  return (
    <div className="space-y-7 pb-8">
      {/* Encabezado principal de Hilary */}
      <section className="relative overflow-hidden rounded-2xl border border-[#DCE8D9] bg-gradient-to-br from-[#EDF5EC] via-[#F7F8F0] to-[#E5F0E8] p-6 sm:p-8">
        <div className="relative z-10 max-w-2xl">
          <span className="inline-flex items-center gap-2 rounded-full border border-[#D5E4D3] bg-white/80 px-3 py-1.5 text-xs font-semibold text-[#2E7D32]">
            <Leaf className="h-4 w-4" />
            SOLANUMIA
          </span>

          <h1 className="mt-4 text-2xl font-bold leading-snug text-gray-800 sm:text-3xl">
            Cuidá tu cultivo desde la primera señal
          </h1>

          <p className="mt-3 max-w-xl text-sm leading-6 text-gray-600">
            Seleccioná una fotografía de una hoja de tomate
            para probar cómo funcionará el análisis de SolanumIA.
            Actualmente estamos trabajando con una demostración.
          </p>

          <Link
            to="/dashboard/crops"
            className="mt-5 inline-flex items-center gap-2 rounded-lg bg-[#2E7D32] px-5 py-3 text-sm font-semibold text-white transition-colors hover:bg-[#256628]"
          >
            <FileImage className="h-5 w-5" />
            Analizar hoja
            <ArrowRight className="h-4 w-4" />
          </Link>

          <p className="mt-3 text-xs leading-5 text-gray-500">
            El prototipo todavía no genera diagnósticos agrícolas.
          </p>
        </div>

        <div className="pointer-events-none absolute right-6 top-1/2 hidden h-64 w-64 -translate-y-1/2 items-center justify-center rounded-full border border-[#D7E7D5] bg-white/30 lg:flex">
          <div className="flex h-44 w-44 items-center justify-center rounded-full bg-[#DDECDD]/70">
            <Leaf
              className="h-24 w-24 text-[#2E7D32]/70"
              strokeWidth={1}
            />
          </div>
        </div>
      </section>

      {/* Estado de la plataforma */}
      <section>
        <div className="mb-4">
          <h2 className="text-lg font-bold text-gray-800">
            Resumen de actividad
          </h2>
          <p className="mt-1 text-sm text-gray-500">
            Estado actual de tu sesión de demostración.
          </p>
        </div>

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
          {tarjetas.map((tarjeta) => {
            const Icono = tarjeta.icono;

            return (
              <div
                key={tarjeta.titulo}
                className="min-w-0 rounded-xl border border-gray-200 bg-white p-5 transition-shadow hover:shadow-md"
              >
                <div
                  className={`mb-4 flex h-12 w-12 items-center justify-center rounded-xl ${tarjeta.fondo}`}
                >
                  <Icono className={`h-6 w-6 ${tarjeta.color}`} />
                </div>

                <h3 className="text-sm text-gray-500">
                  {tarjeta.titulo}
                </h3>

                <p className="mt-2 text-xl font-bold text-gray-800">
                  {tarjeta.valor}
                </p>

                <p className="mt-2 text-xs leading-5 text-gray-500">
                  {tarjeta.descripcion}
                </p>
              </div>
            );
          })}
        </div>
      </section>

      {/* Paneles de información */}
      <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
        <section className="rounded-xl border border-gray-200 bg-white p-4 sm:p-6">
          <div className="mb-4 flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-green-100">
              <ChartNoAxesCombined className="h-5 w-5 text-[#2E7D32]" />
            </div>

            <h2 className="text-lg font-semibold text-gray-800">
              Actividad de análisis
            </h2>
          </div>

          <div className="flex min-h-44 flex-col items-center justify-center rounded-xl border border-dashed border-gray-200 bg-gray-50 p-6 text-center">
            <ChartNoAxesCombined className="mb-3 h-9 w-9 text-gray-400" />

            <p className="font-medium text-gray-700">
              Gráfico todavía no disponible
            </p>

            <p className="mt-2 max-w-sm text-sm text-gray-500">
              Cuando se implemente el registro de análisis,
              podremos visualizar la actividad por fecha.
            </p>
          </div>
        </section>

        <section className="rounded-xl border border-gray-200 bg-white p-4 sm:p-6">
          <div className="mb-4 flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-green-100">
              <Sprout className="h-5 w-5 text-[#2E7D32]" />
            </div>

            <h2 className="text-lg font-semibold text-gray-800">
              Clasificación de hojas
            </h2>
          </div>

          <div className="flex min-h-44 flex-col items-center justify-center rounded-xl border border-dashed border-gray-200 bg-gray-50 p-6 text-center">
            <Sprout className="mb-3 h-9 w-9 text-gray-400" />

            <p className="font-medium text-gray-700">
              Sin clasificaciones disponibles
            </p>

            <p className="mt-2 max-w-sm text-sm text-gray-500">
              Los resultados por categoría se mostrarán
              cuando exista un modelo de IA integrado
              y validado.
            </p>
          </div>
        </section>
      </div>

      {/* Última demostración y accesos rápidos */}
      <div className="grid grid-cols-1 gap-5 lg:grid-cols-3">
        <section className="rounded-xl border border-gray-200 bg-white p-4 sm:p-6 lg:col-span-2">
          <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
            <div>
              <h2 className="text-lg font-semibold text-gray-800">
                Última demostración
              </h2>

              <p className="mt-1 text-sm text-gray-500">
                Información temporal de la sesión actual.
              </p>
            </div>

            {sesion && (
              <Link
                to="/dashboard/risks"
                className="inline-flex min-h-11 items-center gap-2 text-sm font-medium text-[#2E7D32] hover:underline"
              >
                Ver resultado
                <ArrowRight className="h-4 w-4" />
              </Link>
            )}
          </div>

          {sesion ? (
            <div className="rounded-xl border border-green-100 bg-green-50/50 p-5">
              <div className="flex items-start gap-3">
                <CircleCheck className="mt-0.5 h-6 w-6 shrink-0 text-green-700" />

                <div className="min-w-0">
                  <h3 className="font-semibold text-gray-800">
                    Demostración completada
                  </h3>

                  <p className="mt-1 break-all text-sm text-gray-600">
                    {sesion.archivo.name}
                  </p>

                  <p className="mt-3 flex items-start gap-2 text-sm text-gray-600">
                    <CalendarClock aria-hidden="true" className="h-4 w-4 shrink-0" />
                    <time dateTime={sesion.resultado.fecha} className="min-w-0">{fecha}</time>
                  </p>

                  <p className="mt-3 text-sm text-amber-800">
                    No se realizó una evaluación de la imagen
                    mediante inteligencia artificial.
                  </p>
                </div>
              </div>
            </div>
          ) : (
            <div className="rounded-xl border border-dashed border-gray-200 bg-gray-50 p-4 text-center sm:p-8">
              <FileImage className="mx-auto mb-3 h-10 w-10 text-gray-400" />

              <h3 className="font-semibold text-gray-700">
                Todavía no hay una demostración
              </h3>

              <p className="mt-2 text-sm text-gray-500">
                Seleccioná una fotografía para comenzar.
              </p>

              <Link
                to="/dashboard/crops"
                className="mt-4 inline-flex items-center gap-2 rounded-lg bg-[#2E7D32] px-4 py-2.5 text-sm font-medium text-white hover:bg-[#256628]"
              >
                Analizar hoja
                <ArrowRight className="h-4 w-4" />
              </Link>
            </div>
          )}

          <p className="mt-4 text-xs text-gray-500">
            Los datos temporales se eliminan al recargar o cerrar esta pestaña.
            Puedes exportar un resumen de la última demostración en Reportes.
          </p>
        </section>

        <section className="space-y-4">
          <div className="rounded-xl border border-gray-200 bg-white p-4 sm:p-6">
            <h2 className="mb-4 text-lg font-semibold text-gray-800">
              Accesos rápidos
            </h2>

            <div className="space-y-3">
              <Link
                to="/dashboard/crops"
                className="flex items-center justify-between rounded-lg border border-gray-200 p-3 text-sm font-medium text-gray-700 hover:bg-green-50"
              >
                <span className="flex items-center gap-2">
                  <ScanSearch className="h-5 w-5 text-[#2E7D32]" />
                  Analizar hoja
                </span>
                <ArrowRight className="h-4 w-4" />
              </Link>

              <Link
                to="/dashboard/risks"
                className="flex items-center justify-between rounded-lg border border-gray-200 p-3 text-sm font-medium text-gray-700 hover:bg-green-50"
              >
                <span className="flex items-center gap-2">
                  <FileImage className="h-5 w-5 text-[#2E7D32]" />
                  Resultados
                </span>
                <ArrowRight className="h-4 w-4" />
              </Link>

              <Link
                to="/dashboard/ai-predictions"
                className="flex items-center justify-between rounded-lg border border-gray-200 p-3 text-sm font-medium text-gray-700 hover:bg-green-50"
              >
                <span className="flex items-center gap-2">
                  <Leaf className="h-5 w-5 text-[#2E7D32]" />
                  Recomendaciones
                </span>
                <ArrowRight className="h-4 w-4" />
              </Link>
            </div>
          </div>

          <div className="flex items-start gap-3 rounded-xl border border-blue-200 bg-blue-50 p-5">
            <ShieldCheck className="mt-0.5 h-5 w-5 shrink-0 text-blue-700" />

            <p className="text-sm text-blue-800">
              SolanumIA es un prototipo educativo.
              No sustituye la evaluación de un especialista
              agrícola.
            </p>
          </div>
        </section>
      </div>

      <p className="border-t border-gray-200 pt-5 text-center text-xs text-gray-500">
        SolanumIA · Plataforma de apoyo al análisis visual
        de hojas de tomate.
      </p>
    </div>
  );
}
