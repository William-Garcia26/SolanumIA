
import { useState } from "react";
import { Link } from "react-router-dom";
import {
  Bell,
  BrainCircuit,
  CheckCircle,
  Database,
  History,
  Image as ImageIcon,
  LockKeyhole,
  Settings as SettingsIcon,
  ShieldCheck,
  Trash2,
} from "lucide-react";

import { sesionAnalisis } from "../../services/analysisSession";

import {
  consentimientoInicial,
  guardarConsentimiento,
  obtenerConsentimiento,
} from "../../services/consentService";

export default function Settings() {
  const [tieneSesion, setTieneSesion] = useState(
    () => sesionAnalisis.obtener() !== null
  );

  const [consentimiento, setConsentimiento] = useState(
    () => obtenerConsentimiento().respondido
  );

  const [mensaje, setMensaje] = useState("");
  const [mensajePrivacidad, setMensajePrivacidad] = useState("");
  const [errorPrivacidad, setErrorPrivacidad] = useState("");

  // Eliminar la fotografía y el resultado temporal.
  function eliminarDatosSesion() {
    sesionAnalisis.limpiar();
    setTieneSesion(false);

    setMensaje(
      "Se eliminó el resultado temporal y la fotografía " +
      "asociada de la sesión de análisis."
    );
  }

  // Revocar el consentimiento guardado en el navegador.
  function revocarConsentimiento() {
    setErrorPrivacidad("");
    setMensajePrivacidad("");

    const guardado = guardarConsentimiento(consentimientoInicial);

    if (!guardado) {
      setErrorPrivacidad(
        "No fue posible revocar el consentimiento. " +
        "Inténtalo nuevamente."
      );
      return;
    }

    // Eliminar los datos temporales del último análisis.
    sesionAnalisis.limpiar();

    // Actualizar los estados de la pantalla.
    setConsentimiento(false);
    setTieneSesion(false);
    setMensaje("");

    setMensajePrivacidad(
      "Consentimiento revocado correctamente. " +
      "Se eliminaron los datos temporales del último análisis. " +
      "Para analizar otra fotografía, deberás confirmar " +
      "nuevamente el aviso de privacidad."
    );
  }

  return (
    <section className="space-y-6">
      {/* Encabezado */}
      <div>
        <h1 className="text-2xl font-bold text-gray-800">
          Configuración
        </h1>

        <p className="mt-1 text-gray-600">
          Consulta el funcionamiento de SolanumIA y
          administra los datos temporales de tu sesión.
        </p>
      </div>

      {/* Aviso general */}
      <div className="flex items-start gap-3 rounded-xl border border-blue-200 bg-blue-50 p-5">
        <SettingsIcon className="mt-0.5 h-6 w-6 shrink-0 text-blue-700" />

        <div>
          <h2 className="font-semibold text-blue-900">
            Configuración del prototipo
          </h2>

          <p className="mt-1 text-sm text-blue-800">
            Algunas opciones estarán disponibles cuando
            integremos autenticación, almacenamiento y
            el modelo de inteligencia artificial.
          </p>
        </div>
      </div>

      {/* Privacidad y consentimiento */}
      <div className="overflow-hidden rounded-xl border border-gray-200 bg-white">
        <div className="flex items-center gap-3 border-b border-gray-200 p-6">
          <div className="flex h-11 w-11 items-center justify-center rounded-lg bg-purple-100">
            <ShieldCheck className="h-6 w-6 text-purple-700" />
          </div>

          <div>
            <h2 className="text-lg font-semibold text-gray-800">
              Privacidad y consentimiento
            </h2>

            <p className="text-sm text-gray-600">
              Información sobre el uso de fotografías.
            </p>
          </div>
        </div>

        <div className="space-y-5 p-6">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <p className="font-medium text-gray-800">
                Estado del consentimiento
              </p>

              <p className="mt-1 text-sm text-gray-600">
                Indica si ya respondiste las opciones
                de privacidad del prototipo.
              </p>
            </div>

            <span
              className={`rounded-full px-3 py-1.5 text-xs font-semibold ${consentimiento
                  ? "bg-green-100 text-green-800"
                  : "bg-amber-100 text-amber-800"
                }`}
            >
              {consentimiento
                ? "Opciones respondidas"
                : "Pendiente"}
            </span>
          </div>

          <div className="rounded-lg bg-gray-50 p-4">
            <div className="flex items-start gap-3">
              <LockKeyhole className="mt-0.5 h-5 w-5 shrink-0 text-[#2E7D32]" />

              <p className="text-sm leading-6 text-gray-600">
                El flujo de análisis solicita responder
                las opciones de privacidad antes de
                seleccionar fotografías.
              </p>
            </div>
          </div>

          <div className="space-y-3 rounded-lg border border-blue-200 bg-blue-50 p-4 text-sm leading-6 text-blue-900">
            <h3 className="font-semibold">
              Envío de fotografías al servidor
            </h3>

            <p>
              Seleccionar una fotografía o usar «Probar análisis (demo)»
              mantiene la imagen en el navegador. Al pulsar
              «Probar conexión con API», envías el archivo original,
              su nombre y tipo al servidor de SolanumIA.
            </p>

            <p>
              El servidor procesa la fotografía temporalmente para validar
              su formato, tamaño y contenido. Actualmente no genera
              diagnósticos ni utiliza las fotografías para entrenar modelos.
              No se guarda un historial permanente ni se almacenan
              fotografías en una base de datos.
            </p>

            <p>
              Eliminar los datos de la sesión o revocar el consentimiento
              borra los datos temporales del navegador. Estas acciones,
              al igual que cancelar un envío, no revierten una transferencia
              ya realizada al servidor. Evita incluir personas, documentos
              u otros datos personales en la fotografía o en el nombre del archivo.
            </p>
          </div>

          {/* Acciones de privacidad */}
          <div className="flex flex-wrap gap-3">
            <Link
              to="/dashboard/crops"
              className="inline-flex items-center gap-2 rounded-lg border border-[#2E7D32] px-5 py-3 text-sm font-semibold text-[#2E7D32] hover:bg-green-50"
            >
              <ShieldCheck className="h-5 w-5" />
              Ir a las opciones de privacidad
            </Link>

            <button
              type="button"
              onClick={revocarConsentimiento}
              disabled={!consentimiento}
              className="inline-flex items-center gap-2 rounded-lg border border-red-600 px-5 py-3 text-sm font-semibold text-red-600 hover:bg-red-50 disabled:cursor-not-allowed disabled:opacity-50"
            >
              <Trash2 className="h-5 w-5" />
              Revocar consentimiento
            </button>
          </div>

          {/* Mensajes de privacidad */}
          {mensajePrivacidad && (
            <div
              role="status"
              className="flex items-start gap-2 rounded-lg bg-green-50 p-4 text-sm text-green-800"
            >
              <CheckCircle className="h-5 w-5 shrink-0" />
              <p>{mensajePrivacidad}</p>
            </div>
          )}

          {errorPrivacidad && (
            <p
              role="alert"
              className="rounded-lg bg-red-50 p-4 text-sm text-red-700"
            >
              {errorPrivacidad}
            </p>
          )}

          <p className="text-xs text-gray-500">
            Puedes revocar el consentimiento en cualquier
            momento. Esta acción elimina el último análisis
            temporal y requiere confirmar nuevamente el aviso
            antes de seleccionar otra fotografía.
          </p>
        </div>
      </div>

      {/* Datos temporales */}
      <div className="overflow-hidden rounded-xl border border-gray-200 bg-white">
        <div className="flex items-center gap-3 border-b border-gray-200 p-6">
          <div className="flex h-11 w-11 items-center justify-center rounded-lg bg-green-100">
            <Database className="h-6 w-6 text-[#2E7D32]" />
          </div>

          <div>
            <h2 className="text-lg font-semibold text-gray-800">
              Datos de la sesión
            </h2>

            <p className="text-sm text-gray-600">
              Administra la última demostración.
            </p>
          </div>
        </div>

        <div className="space-y-5 p-6">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <p className="font-medium text-gray-800">
                Último resultado
              </p>

              <p className="mt-1 text-sm text-gray-600">
                Fotografía y resultado conservados
                temporalmente en memoria.
              </p>
            </div>

            <span
              className={`rounded-full px-3 py-1.5 text-xs font-semibold ${tieneSesion
                  ? "bg-green-100 text-green-800"
                  : "bg-gray-100 text-gray-600"
                }`}
            >
              {tieneSesion
                ? "Disponible"
                : "Sin datos"}
            </span>
          </div>

          <button
            type="button"
            onClick={eliminarDatosSesion}
            disabled={!tieneSesion}
            className="inline-flex items-center gap-2 rounded-lg bg-red-600 px-5 py-3 text-sm font-semibold text-white hover:bg-red-700 disabled:cursor-not-allowed disabled:bg-gray-300"
          >
            <Trash2 className="h-5 w-5" />
            Eliminar datos de la sesión
          </button>

          {mensaje && (
            <div
              role="status"
              className="flex items-start gap-2 rounded-lg bg-green-50 p-4 text-sm text-green-800"
            >
              <CheckCircle className="h-5 w-5 shrink-0" />
              {mensaje}
            </div>
          )}

          <p className="text-xs text-gray-500">
            Esta acción limpia la sesión temporal de análisis.
            No modifica las opciones de consentimiento
            ni elimina archivos de tu dispositivo.
          </p>
        </div>
      </div>

      {/* Funciones pendientes */}
      <div className="rounded-xl border border-gray-200 bg-white">
        <div className="border-b border-gray-200 p-6">
          <h2 className="text-lg font-semibold text-gray-800">
            Funciones en desarrollo
          </h2>

          <p className="mt-1 text-sm text-gray-600">
            Opciones que se habilitarán en futuras etapas.
          </p>
        </div>

        <div className="divide-y divide-gray-100 px-6">
          {/* Notificaciones */}
          <div className="flex items-start gap-4 py-5">
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-blue-100">
              <Bell className="h-5 w-5 text-blue-700" />
            </div>

            <div>
              <h3 className="font-medium text-gray-800">
                Notificaciones
              </h3>

              <p className="mt-1 text-sm text-gray-600">
                Los avisos por correo y las notificaciones
                automáticas todavía no están implementados.
              </p>
            </div>
          </div>

          {/* Historial */}
          <div className="flex items-start gap-4 py-5">
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-amber-100">
              <History className="h-5 w-5 text-amber-700" />
            </div>

            <div>
              <h3 className="font-medium text-gray-800">
                Historial de análisis
              </h3>

              <p className="mt-1 text-sm text-gray-600">
                Todavía no se guardan múltiples análisis
                para consultas posteriores.
              </p>
            </div>
          </div>

          {/* Preferencias */}
          <div className="flex items-start gap-4 py-5">
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-green-100">
              <ImageIcon className="h-5 w-5 text-[#2E7D32]" />
            </div>

            <div>
              <h3 className="font-medium text-gray-800">
                Preferencias de análisis
              </h3>

              <p className="mt-1 text-sm text-gray-600">
                Las opciones avanzadas se incorporarán
                cuando exista un flujo de análisis real.
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Información del modelo */}
      <div className="rounded-xl border border-gray-200 bg-white p-6">
        <div className="flex items-start gap-4">
          <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-lg bg-orange-100">
            <BrainCircuit className="h-6 w-6 text-orange-600" />
          </div>

          <div>
            <h2 className="text-lg font-semibold text-gray-800">
              Modelo de inteligencia artificial
            </h2>

            <p className="mt-2 text-sm leading-6 text-gray-600">
              SolanumIA está preparando la integración
              de un modelo para el análisis visual de
              hojas de tomate. Actualmente, el sistema
              solo demuestra el flujo de carga y presentación
              de resultados.
            </p>

            <p className="mt-3 text-sm font-medium text-amber-700">
              Estado: modelo no conectado al frontend.
            </p>
          </div>
        </div>
      </div>
    </section>
  );
}
