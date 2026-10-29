
import { useRef, useState } from "react";
import { Link } from "react-router-dom";
import * as Dialog from "@radix-ui/react-dialog";
import {
  Calendar,
  Download,
  Eye,
  FileImage,
  FileSearch,
  FileText,
  Filter,
  Search,
  ShieldCheck,
  X,
} from "lucide-react";

import { sesionAnalisis } from "../../services/analysisSession";

function obtenerFechaLocal(fecha: string): string {
  const valor = new Date(fecha);

  const anio = valor.getFullYear();
  const mes = String(valor.getMonth() + 1).padStart(2, "0");
  const dia = String(valor.getDate()).padStart(2, "0");

  return `${anio}-${mes}-${dia}`;
}

export default function Reports() {
  const [sesion] = useState(() => sesionAnalisis.obtener());

  const [searchTerm, setSearchTerm] = useState("");
  const [categoryFilter, setCategoryFilter] = useState("Todas");
  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");
  const [showDetails, setShowDetails] = useState(false);
  const [exportMessage, setExportMessage] = useState("");
  const [exportError, setExportError] = useState("");
  const searchRef = useRef<HTMLInputElement>(null);
  const invalidDates = Boolean(startDate && endDate && startDate > endDate);
  const hasFilters = Boolean(searchTerm || startDate || endDate || categoryFilter !== "Todas");

  function limpiarFiltros() {
    setSearchTerm("");
    setCategoryFilter("Todas");
    setStartDate("");
    setEndDate("");
    searchRef.current?.focus();
  }

  const reporte = sesion
    ? {
        nombre: sesion.archivo.name,
        fecha: obtenerFechaLocal(sesion.resultado.fecha),
        fechaCompleta: new Date(
          sesion.resultado.fecha
        ).toLocaleString("es-NI"),
        tipo: "Demostración",
        estado: "Completada",
      }
    : null;

  const coincideBusqueda =
    !!reporte &&
    (
      reporte.nombre
        .toLowerCase()
        .includes(searchTerm.trim().toLowerCase()) ||
      reporte.tipo
        .toLowerCase()
        .includes(searchTerm.trim().toLowerCase())
    );

  const coincideCategoria =
    categoryFilter === "Todas" ||
    categoryFilter === reporte?.tipo;

  const coincideFecha =
    !!reporte &&
    (!startDate || reporte.fecha >= startDate) &&
    (!endDate || reporte.fecha <= endDate);

  const mostrarReporte =
    !!reporte &&
    !invalidDates &&
    coincideBusqueda &&
    coincideCategoria &&
    coincideFecha;

  function exportarReporte() {
    if (!reporte || !sesion) return;
    setExportMessage("");
    setExportError("");

    const nombreSeguro = reporte.nombre.replace(
      /[\r\n]/g,
      " "
    );

    const contenido = [
      "SOLANUMIA - REPORTE DE DEMOSTRACION",
      "================================",
      "",
      `Archivo: ${nombreSeguro}`,
      `Fecha: ${reporte.fechaCompleta}`,
      `Tipo: ${reporte.tipo}`,
      `Estado: ${reporte.estado}`,
      "",
      "Evaluacion mediante IA: No realizada",
      "Diagnostico agricola: No disponible",
      "",
      "Este documento corresponde a una demostracion.",
      "No contiene predicciones ni diagnosticos reales.",
      "La fotografia no se incluye en el reporte.",
      "",
      "Consulta con un especialista agricola antes",
      "de tomar decisiones sobre tratamientos.",
    ].join("\n");

    const blob = new Blob([contenido], {
      type: "text/plain;charset=utf-8",
    });

    try {
      const url = URL.createObjectURL(blob);
      const enlace = document.createElement("a");
      try {
        enlace.href = url;
        enlace.download = "solanumia-reporte-demo.txt";
        document.body.appendChild(enlace);
        enlace.click();
        setExportMessage("Se preparó el reporte TXT. Revisa las descargas de tu navegador.");
      } finally {
        enlace.remove();
        // Let the browser start reading the file before releasing its URL.
        setTimeout(() => URL.revokeObjectURL(url), 0);
      }
    } catch {
      setExportError("No se pudo preparar el reporte. Intenta exportarlo de nuevo.");
    }
  }

  const tarjetas = [
    {
      titulo: "Registros en sesión",
      valor: sesion ? "1" : "0",
      icono: FileImage,
      fondo: "bg-blue-100",
      color: "text-blue-700",
    },
    {
      titulo: "Demostraciones completadas",
      valor: sesion ? "1" : "0",
      icono: FileSearch,
      fondo: "bg-green-100",
      color: "text-green-700",
    },
    {
      titulo: "Diagnósticos reales",
      valor: "No disponibles",
      icono: ShieldCheck,
      fondo: "bg-amber-100",
      color: "text-amber-700",
    },
  ];

  return (
    <Dialog.Root open={showDetails} onOpenChange={setShowDetails}>
    <section className="min-w-0 space-y-6">
      {/* Encabezado */}
      <div>
        <h1 className="text-2xl font-bold text-gray-800">
          Reportes
        </h1>

        <p className="mt-1 text-gray-600">
          Consulta y exporta la información disponible
          de tu última demostración.
        </p>
      </div>

      {/* Aviso */}
      <div className="flex items-start gap-3 rounded-xl border border-blue-200 bg-blue-50 p-5">
        <ShieldCheck className="mt-0.5 h-5 w-5 shrink-0 text-blue-700" />

        <p className="text-sm text-blue-800">
          SolanumIA todavía no dispone de un historial
          permanente ni de diagnósticos generados por IA.
          Los datos de esta sección se mantienen únicamente
          en la memoria de la aplicación.
        </p>
      </div>

      {/* Resumen */}
      <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
        {tarjetas.map((tarjeta) => {
          const Icono = tarjeta.icono;

          return (
            <div
              key={tarjeta.titulo}
              className="rounded-xl border border-gray-200 bg-white p-4 sm:p-6"
            >
              <div
                className={`mb-3 flex h-11 w-11 items-center justify-center rounded-lg ${tarjeta.fondo}`}
              >
                <Icono
                  className={`h-5 w-5 ${tarjeta.color}`}
                />
              </div>

              <p className="text-sm text-gray-600">
                {tarjeta.titulo}
              </p>

              <p className="mt-2 text-2xl font-bold text-gray-800">
                {tarjeta.valor}
              </p>
            </div>
          );
        })}
      </div>

      {/* Filtros */}
      {reporte && <div className="rounded-xl border border-gray-200 bg-white p-4 sm:p-6">
        <h2 className="mb-4 text-lg font-semibold text-gray-800">
          Buscar y filtrar reportes
        </h2>

        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-4">
          <div>
            <label
              htmlFor="buscar-reporte"
              className="mb-2 block text-sm font-medium text-gray-700"
            >
              Buscar archivo
            </label>

            <div className="relative">
              <Search className="absolute left-3 top-1/2 h-5 w-5 -translate-y-1/2 text-gray-400" />

              <input
                id="buscar-reporte"
                ref={searchRef}
                type="search"
                value={searchTerm}
                onChange={(event) =>
                  setSearchTerm(event.target.value)
                }
                placeholder="Buscar fotografía..."
                className="w-full rounded-lg border border-gray-300 py-3 pl-10 pr-4 outline-none focus:border-[#2E7D32]"
              />
            </div>
          </div>

          <div>
            <label
              htmlFor="categoria-reporte"
              className="mb-2 block text-sm font-medium text-gray-700"
            >
              Tipo de registro
            </label>

            <select
              id="categoria-reporte"
              value={categoryFilter}
              onChange={(event) =>
                setCategoryFilter(event.target.value)
              }
              className="w-full rounded-lg border border-gray-300 px-4 py-3 outline-none focus:border-[#2E7D32]"
            >
              <option value="Todas">Todos</option>
              <option value="Demostración">Demostración</option>
            </select>
          </div>

          <div>
            <label
              htmlFor="fecha-desde"
              className="mb-2 block text-sm font-medium text-gray-700"
            >
              Desde
            </label>

            <div className="relative">
              <Calendar className="absolute left-3 top-1/2 h-5 w-5 -translate-y-1/2 text-gray-400" />

              <input
                id="fecha-desde"
                type="date"
                value={startDate}
                max={endDate || undefined}
                aria-invalid={invalidDates}
                aria-describedby={invalidDates ? "error-fechas" : undefined}
                onChange={(event) =>
                  setStartDate(event.target.value)
                }
                className="w-full rounded-lg border border-gray-300 py-3 pl-10 pr-3 outline-none focus:border-[#2E7D32]"
              />
            </div>
          </div>

          <div>
            <label
              htmlFor="fecha-hasta"
              className="mb-2 block text-sm font-medium text-gray-700"
            >
              Hasta
            </label>

            <div className="relative">
              <Calendar className="absolute left-3 top-1/2 h-5 w-5 -translate-y-1/2 text-gray-400" />

              <input
                id="fecha-hasta"
                type="date"
                value={endDate}
                min={startDate || undefined}
                aria-invalid={invalidDates}
                aria-describedby={invalidDates ? "error-fechas" : undefined}
                onChange={(event) =>
                  setEndDate(event.target.value)
                }
                className="w-full rounded-lg border border-gray-300 py-3 pl-10 pr-3 outline-none focus:border-[#2E7D32]"
              />
            </div>
          </div>
        </div>

        {invalidDates && (
          <p id="error-fechas" role="alert" className="mt-4 text-sm text-red-700">
            La fecha «Desde» debe ser anterior o igual a la fecha «Hasta».
          </p>
        )}
        <p role="status" aria-atomic="true" className="mt-4 flex items-center gap-2 text-sm text-gray-600">
          <Filter aria-hidden="true" className="h-4 w-4 shrink-0" />
          {invalidDates ? "Revisa el intervalo de fechas." : mostrarReporte ? "1 reporte encontrado" : "0 reportes encontrados"}
        </p>
        {hasFilters && (
          <button type="button" onClick={limpiarFiltros} className="mt-3 min-h-11 rounded-lg border border-gray-300 px-4 py-2 text-sm font-semibold text-[#2E7D32] hover:bg-gray-50">
            Limpiar filtros
          </button>
        )}
      </div>}

      <p role="status" aria-atomic="true" className={exportMessage ? "text-sm text-green-800" : "sr-only"}>{exportMessage}</p>
      {exportError && <p role="alert" className="rounded-lg bg-red-50 p-4 text-sm text-red-700">{exportError}</p>}

      {/* Registro disponible */}
      <div className="overflow-hidden rounded-xl border border-gray-200 bg-white">
        <div className="border-b border-gray-200 p-4 sm:p-6">
          <h2 className="text-lg font-semibold text-gray-800">
            Registro de análisis
          </h2>

          <p className="mt-1 text-sm text-gray-600">
            Última demostración realizada en esta sesión.
          </p>
        </div>

        {mostrarReporte && reporte ? (
          <div className="flex flex-col justify-between gap-4 p-4 sm:p-6 lg:flex-row lg:items-center">
            <div className="flex min-w-0 flex-1 items-start gap-3 sm:gap-4">
              <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-lg bg-green-100">
                <FileText className="h-6 w-6 text-[#2E7D32]" />
              </div>

              <div className="min-w-0">
                <h3 className="break-all font-semibold text-gray-800">
                  {reporte.nombre}
                </h3>

                <p className="mt-1 text-sm text-gray-600">
                  Demostración del flujo de análisis
                </p>

                <div className="mt-2 flex flex-wrap items-center gap-3">
                  <span className="text-sm text-gray-500">
                    {reporte.fechaCompleta}
                  </span>

                  <span className="rounded-full bg-green-100 px-3 py-1 text-xs font-medium text-green-800">
                    {reporte.tipo}
                  </span>
                </div>
              </div>
            </div>

            <div className="flex shrink-0 flex-col gap-3 sm:flex-row sm:flex-wrap">
              <Dialog.Trigger asChild><button
                type="button"
                className="flex min-h-11 items-center justify-center gap-2 rounded-lg border border-gray-300 px-4 py-2 text-sm font-medium hover:bg-gray-50"
              >
                <Eye className="h-4 w-4" />
                Ver detalles
              </button></Dialog.Trigger>

              <button
                type="button"
                onClick={exportarReporte}
                className="flex min-h-11 items-center justify-center gap-2 rounded-lg bg-[#1976D2] px-4 py-2 text-sm font-medium text-white hover:bg-[#1565C0]"
              >
                <Download className="h-4 w-4" />
                Exportar TXT
              </button>
            </div>
          </div>
        ) : (
          <div className="p-5 text-center sm:p-10">
            <FileSearch className="mx-auto mb-3 h-12 w-12 text-gray-400" />

            <h3 className="font-semibold text-gray-800">
              {reporte
                ? "No se encontraron coincidencias"
                : "Todavía no hay reportes"}
            </h3>

            <p className="mt-2 text-sm text-gray-600">
              {reporte
                ? "Modifica los filtros para consultar el registro disponible."
                : "Realiza una demostración para generar un registro temporal. Los reportes se eliminan al recargar o cerrar esta pestaña."}
            </p>

            {!reporte && (
              <Link
                to="/dashboard/crops"
                className="mt-5 inline-flex items-center gap-2 rounded-lg bg-[#2E7D32] px-5 py-3 font-medium text-white hover:bg-[#256628]"
              >
                Analizar hoja
              </Link>
            )}
          </div>
        )}
      </div>

      {/* Modal de detalles */}
      {reporte && (
        <Dialog.Portal>
          <Dialog.Overlay className="fixed inset-0 z-50 bg-black/40" />
          <Dialog.Content
            className="fixed left-1/2 top-1/2 z-50 max-h-[calc(100dvh_-_2rem)] w-[calc(100%_-_2rem)] max-w-lg -translate-x-1/2 -translate-y-1/2 overflow-y-auto rounded-xl border border-gray-200 bg-white p-4 shadow-xl sm:p-6"
          >
            <div className="mb-5 flex items-start justify-between gap-4">
              <div>
                <Dialog.Title
                  className="text-lg font-semibold text-gray-800"
                >
                  Detalles de la demostración
                </Dialog.Title>

                <p className="mt-1 text-sm text-gray-600">
                  {reporte.fechaCompleta}
                </p>
              </div>

              <Dialog.Close asChild><button
                type="button"
                aria-label="Cerrar detalles"
                className="flex h-11 w-11 shrink-0 items-center justify-center rounded-lg text-gray-600 hover:bg-gray-100"
              >
                <X className="h-5 w-5" />
              </button></Dialog.Close>
            </div>

            <div className="space-y-4 text-sm">
              <p className="break-all">
                <strong>Archivo:</strong> {reporte.nombre}
              </p>

              <p>
                <strong>Tipo:</strong> {reporte.tipo}
              </p>

              <p>
                <strong>Estado:</strong> {reporte.estado}
              </p>

              <p>
                <strong>Diagnóstico:</strong> No disponible
              </p>

              <Dialog.Description className="rounded-lg bg-amber-50 p-4 text-amber-900">
                La fotografía no ha sido evaluada por
                inteligencia artificial.
              </Dialog.Description>
            </div>

            <Dialog.Close asChild><button
              type="button"
              className="mt-6 w-full rounded-lg bg-[#2E7D32] px-5 py-3 font-medium text-white hover:bg-[#256628]"
            >
              Cerrar
            </button></Dialog.Close>
          </Dialog.Content>
        </Dialog.Portal>
      )}
    </section>
    </Dialog.Root>
  );
}
