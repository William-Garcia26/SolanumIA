
import { useState } from "react";
import { Link } from "react-router-dom";
import {
  ArrowRight,
  CalendarClock,
  CircleCheck,
  FileImage,
  Leaf,
  Settings,
  ShieldCheck,
  User,
} from "lucide-react";

import { sesionAnalisis } from "../../services/analysisSession";

export default function UserProfile() {
  const [sesion] = useState(() => sesionAnalisis.obtener());

  const fecha = sesion
    ? new Date(sesion.resultado.fecha).toLocaleString("es-NI")
    : null;

  const activityStats = [
    {
      label: "Fotografías en sesión",
      value: sesion ? "1" : "0",
      icon: FileImage,
    },
    {
      label: "Demostraciones completadas",
      value: sesion ? "1" : "0",
      icon: CircleCheck,
    },
    {
      label: "Diagnósticos reales",
      value: "No disponibles",
      icon: ShieldCheck,
    },
  ];

  return (
    <section className="space-y-6">
      {/* Encabezado */}
      <div>
        <h1 className="text-2xl font-bold text-gray-800">
          Perfil
        </h1>

        <p className="mt-1 text-gray-600">
          Consulta el estado de tu sesión y las funciones
          disponibles en SolanumIA.
        </p>
      </div>

      {/* Tarjeta de perfil con diseño de Hilary */}
      <div className="overflow-hidden rounded-xl border border-gray-200 bg-white">
        <div className="h-32 bg-gradient-to-r from-[#2E7D32] to-[#1976D2]" />

        <div className="px-4 pb-6 sm:px-8 sm:pb-8">
          <div className="-mt-12 mb-6 flex flex-wrap items-end gap-5">
            <div className="flex h-24 w-24 items-center justify-center rounded-xl border-4 border-white bg-green-100 shadow-md">
              <User className="h-12 w-12 text-[#2E7D32]" />
            </div>

            <div className="pb-2">
              <h2 className="text-2xl font-bold text-gray-800">
                Modo demostración
              </h2>

              <p className="text-sm text-gray-600">
                Sin cuenta de usuario
              </p>
            </div>
          </div>

          <div className="grid grid-cols-1 gap-6 md:grid-cols-2">
            <div className="space-y-4">
              <div>
                <p className="text-sm text-gray-500">
                  Estado de la cuenta
                </p>
                <p className="mt-1 font-semibold text-gray-800">
                  Acceso de demostración
                </p>
              </div>

              <div>
                <p className="text-sm text-gray-500">
                  Correo electrónico
                </p>
                <p className="mt-1 font-semibold text-gray-800">
                  No registrado
                </p>
              </div>
            </div>

            <div className="space-y-4">
              <div>
                <p className="text-sm text-gray-500">
                  Región de referencia
                </p>
                <p className="mt-1 font-semibold text-gray-800">
                  Nicaragua
                </p>
              </div>

              <div>
                <p className="text-sm text-gray-500">
                  Autenticación
                </p>
                <p className="mt-1 font-semibold text-amber-700">
                  Todavía no implementada
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Actividad de sesión */}
      <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
        {activityStats.map((stat) => {
          const Icon = stat.icon;

          return (
            <div
              key={stat.label}
              className="rounded-xl border border-gray-200 bg-white p-4 sm:p-6"
            >
              <div className="mb-3 flex h-11 w-11 items-center justify-center rounded-lg bg-green-100">
                <Icon className="h-5 w-5 text-[#2E7D32]" />
              </div>

              <p className="text-sm text-gray-600">
                {stat.label}
              </p>

              <p className="mt-2 text-xl font-bold text-gray-800">
                {stat.value}
              </p>
            </div>
          );
        })}
      </div>

      {/* Última actividad */}
      <div className="rounded-xl border border-gray-200 bg-white">
        <div className="border-b border-gray-200 p-4 sm:p-6">
          <h2 className="text-lg font-semibold text-gray-800">
            Mi actividad
          </h2>

          <p className="mt-1 text-sm text-gray-600">
            Información temporal de esta demostración.
          </p>
        </div>

        <div className="p-4 sm:p-6">
          {sesion ? (
            <div className="rounded-xl border border-green-100 bg-green-50/50 p-5">
              <div className="flex items-start gap-3">
                <CircleCheck className="h-6 w-6 shrink-0 text-green-700" />

                <div className="min-w-0 flex-1">
                  <h3 className="font-semibold text-gray-800">
                    Última demostración completada
                  </h3>

                  <p className="mt-2 break-all text-sm text-gray-600">
                    {sesion.archivo.name}
                  </p>

                  <p className="mt-3 flex items-start gap-2 text-sm text-gray-600">
                    <CalendarClock aria-hidden="true" className="h-4 w-4 shrink-0" />
                    <time dateTime={sesion.resultado.fecha} className="min-w-0">{fecha}</time>
                  </p>

                  <Link
                    to="/dashboard/risks"
                    className="mt-4 inline-flex min-h-11 items-center gap-2 text-sm font-semibold text-[#2E7D32] hover:underline"
                  >
                    Ver resultado
                    <ArrowRight className="h-4 w-4" />
                  </Link>
                </div>
              </div>
            </div>
          ) : (
            <div className="rounded-xl bg-gray-50 p-4 text-center sm:p-8">
              <FileImage className="mx-auto mb-3 h-10 w-10 text-gray-400" />

              <h3 className="font-semibold text-gray-800">
                Sin actividad disponible
              </h3>

              <p className="mt-2 text-sm text-gray-600">
                No hay una demostración guardada en esta sesión.
                Selecciona una fotografía para comenzar. Los datos temporales
                se eliminan al recargar o cerrar esta pestaña.
              </p>

              <Link
                to="/dashboard/crops"
                className="mt-4 inline-flex items-center gap-2 rounded-lg bg-[#2E7D32] px-5 py-3 text-sm font-medium text-white"
              >
                Analizar hoja
                <ArrowRight className="h-4 w-4" />
              </Link>
            </div>
          )}
        </div>
      </div>

      {/* Información del sistema */}
      <div className="rounded-xl border border-gray-200 bg-white p-4 sm:p-6">
        <div className="flex items-start gap-3">
          <ShieldCheck className="mt-0.5 h-6 w-6 shrink-0 text-blue-700" />

          <div>
            <h2 className="font-semibold text-gray-800">
              Privacidad y funcionamiento
            </h2>

            <p className="mt-2 text-sm leading-6 text-gray-600">
              SolanumIA todavía no tiene cuentas de usuario
              ni almacena un historial permanente de análisis.
              La última fotografía y su resultado de demostración
              se mantienen temporalmente en la memoria del navegador.
            </p>

            <p className="mt-2 text-sm text-gray-600">
              El sistema no realiza diagnósticos agrícolas reales.
            </p>
          </div>
        </div>
      </div>

      {/* Acciones disponibles */}
      <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
        <Link
          to="/dashboard/settings"
          className="flex items-center justify-center gap-2 rounded-lg border border-gray-300 bg-white px-6 py-3 font-medium text-gray-700 hover:bg-gray-50"
        >
          <Settings className="h-5 w-5" />
          Configuración
        </Link>

        <Link
          to="/dashboard/ai-predictions"
          className="flex items-center justify-center gap-2 rounded-lg bg-[#2E7D32] px-6 py-3 font-medium text-white hover:bg-[#256628]"
        >
          <Leaf className="h-5 w-5" />
          Recomendaciones
        </Link>
      </div>
    </section>
  );
}
