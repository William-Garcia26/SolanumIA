
import { useState } from "react";
import { Link } from "react-router-dom";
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
        .includes(searchTerm.toLowerCase()) ||
      reporte.tipo
        .toLowerCase()
        .includes(searchTerm.toLowerCase())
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
    coincideBusqueda &&
    coincideCategoria &&
    coincideFecha;

  function exportarReporte() {
    if (!reporte || !sesion) return;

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

    const url = URL.createObjectURL(blob);
    const enlace = document.createElement("a");

    enlace.href = url;
    enlace.download = "solanumia-reporte-demo.txt";

    document.body.appendChild(enlace);
    enlace.click();
    enlace.remove();

    URL.revokeObjectURL(url);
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
    <section className="space-y-6">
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
              className="rounded-xl border border-gray-200 bg-white p-6"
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
      <div className="rounded-xl border border-gray-200 bg-white p-6">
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
                onChange={(event) =>
                  setEndDate(event.target.value)
                }
                className="w-full rounded-lg border border-gray-300 py-3 pl-10 pr-3 outline-none focus:border-[#2E7D32]"
              />
            </div>
          </div>
        </div>

        <p className="mt-4 flex items-center gap-2 text-sm text-gray-600">
          <Filter className="h-4 w-4" />
          {mostrarReporte ? 1 : 0} reporte(s) encontrado(s)
        </p>
      </div>

      {/* Registro disponible */}
      <div className="overflow-hidden rounded-xl border border-gray-200 bg-white">
        <div className="border-b border-gray-200 p-6">
          <h2 className="text-lg font-semibold text-gray-800">
            Registro de análisis
          </h2>

          <p className="mt-1 text-sm text-gray-600">
            Última demostración realizada en esta sesión.
          </p>
        </div>

        {mostrarReporte && reporte ? (
          <div className="flex flex-col justify-between gap-4 p-6 lg:flex-row lg:items-center">
            <div className="flex min-w-0 items-start gap-4">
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

            <div className="flex flex-wrap gap-3">
              <button
                type="button"
                onClick={() => setShowDetails(true)}
                className="flex items-center gap-2 rounded-lg border border-gray-300 px-4 py-2 text-sm font-medium hover:bg-gray-50"
              >
                <Eye className="h-4 w-4" />
                Ver detalles
              </button>

              <button
                type="button"
                onClick={exportarReporte}
                className="flex items-center gap-2 rounded-lg bg-[#1976D2] px-4 py-2 text-sm font-medium text-white hover:bg-[#1565C0]"
              >
                <Download className="h-4 w-4" />
                Exportar TXT
              </button>
            </div>
          </div>
        ) : (
          <div className="p-10 text-center">
            <FileSearch className="mx-auto mb-3 h-12 w-12 text-gray-400" />

            <h3 className="font-semibold text-gray-800">
              {reporte
                ? "No se encontraron coincidencias"
                : "Todavía no hay reportes"}
            </h3>

            <p className="mt-2 text-sm text-gray-600">
              {reporte
                ? "Modifica los filtros para consultar el registro disponible."
                : "Realiza una demostración para generar un registro temporal."}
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
      {showDetails && reporte && (
        <div
          role="presentation"
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4"
        >
          <div
            role="dialog"
            aria-modal="true"
            aria-labelledby="titulo-detalles-reporte"
            className="w-full max-w-lg rounded-xl border border-gray-200 bg-white p-6 shadow-xl"
          >
            <div className="mb-5 flex items-start justify-between gap-4">
              <div>
                <h2
                  id="titulo-detalles-reporte"
                  className="text-lg font-semibold text-gray-800"
                >
                  Detalles de la demostración
                </h2>

                <p className="mt-1 text-sm text-gray-600">
                  {reporte.fechaCompleta}
                </p>
              </div>

              <button
                type="button"
                onClick={() => setShowDetails(false)}
                aria-label="Cerrar detalles"
                className="text-gray-500 hover:text-gray-800"
              >
                <X className="h-5 w-5" />
              </button>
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

              <div className="rounded-lg bg-amber-50 p-4 text-amber-900">
                La fotografía no ha sido evaluada por
                inteligencia artificial.
              </div>
            </div>

            <button
              type="button"
              onClick={() => setShowDetails(false)}
              className="mt-6 w-full rounded-lg bg-[#2E7D32] px-5 py-3 font-medium text-white hover:bg-[#256628]"
            >
              Cerrar
            </button>
          </div>
        </div>
      )}
    </section>
  );
}
