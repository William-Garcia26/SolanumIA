
import {
  FileText,
  Download,
  Calendar,
  Filter,
  Image,
  Search,
  Eye,
  Activity,
  Leaf,
  FlaskConical,
} from "lucide-react";
import { useState } from "react";

const analysisReports = [
  {
    id: 1,
    name: "Análisis de hoja de tomate",
    result: "Posible tizón temprano",
    category: "Enfermedad",
    confidence: 94,
    date: "2026-10-22",
    status: "Completado",
  },
  {
    id: 2,
    name: "Análisis de hoja de tomate",
    result: "Posible deficiencia de nitrógeno",
    category: "Deficiencia nutricional",
    confidence: 87,
    date: "2026-10-21",
    status: "Completado",
  },
  {
    id: 3,
    name: "Análisis de hoja de tomate",
    result: "Hoja aparentemente saludable",
    category: "Saludable",
    confidence: 96,
    date: "2026-10-19",
    status: "Completado",
  },
  {
    id: 4,
    name: "Análisis de hoja de tomate",
    result: "Posible deficiencia de potasio",
    category: "Deficiencia nutricional",
    confidence: 82,
    date: "2026-10-17",
    status: "Completado",
  },
];

export default function Reports() {
  const [searchTerm, setSearchTerm] = useState("");
  const [categoryFilter, setCategoryFilter] = useState("Todas");
  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");
  const [selectedReport, setSelectedReport] =
    useState<(typeof analysisReports)[number] | null>(null);

  const filteredReports = analysisReports.filter((report) => {
    const matchesSearch =
      report.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      report.result.toLowerCase().includes(searchTerm.toLowerCase());

    const matchesCategory =
      categoryFilter === "Todas" || report.category === categoryFilter;

    const matchesStart = !startDate || report.date >= startDate;
    const matchesEnd = !endDate || report.date <= endDate;

    return (
      matchesSearch &&
      matchesCategory &&
      matchesStart &&
      matchesEnd
    );
  });

  const handleExport = (report: (typeof analysisReports)[number]) => {
    const content = [
      "REPORTE DE ANÁLISIS - SOLENUM AI",
      "",
      `Nombre: ${report.name}`,
      `Resultado: ${report.result}`,
      `Categoría: ${report.category}`,
      `Confianza del modelo: ${report.confidence}%`,
      `Fecha: ${report.date}`,
      `Estado: ${report.status}`,
      "",
      "Nota: resultado ilustrativo. Debe confirmarse con el análisis real.",
    ].join("\n");

    const blob = new Blob([content], {
      type: "text/plain;charset=utf-8",
    });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");

    link.href = url;
    link.download = `reporte-solenum-${report.id}.txt`;
    link.click();

    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-6">
      {/* Encabezado */}
      <div>
        <h1 className="text-2xl font-bold text-gray-800">
          Reportes
        </h1>
        <p className="text-gray-600 mt-1">
          Consulta el historial y los resultados de los análisis de hojas de tomate.
        </p>
      </div>

      {/* Resumen */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-white rounded-xl p-6 border border-gray-200">
          <div className="w-10 h-10 bg-[#1976D2]/10 rounded-lg flex items-center justify-center mb-3">
            <Image className="w-5 h-5 text-[#1976D2]" />
          </div>
          <p className="text-sm text-gray-600 mb-1">Análisis realizados</p>
          <p className="text-3xl font-bold text-gray-800">
            {analysisReports.length}
          </p>
        </div>

        <div className="bg-white rounded-xl p-6 border border-gray-200">
          <div className="w-10 h-10 bg-red-100 rounded-lg flex items-center justify-center mb-3">
            <Activity className="w-5 h-5 text-red-600" />
          </div>
          <p className="text-sm text-gray-600 mb-1">Posibles enfermedades</p>
          <p className="text-3xl font-bold text-gray-800">
            {analysisReports.filter((r) => r.category === "Enfermedad").length}
          </p>
        </div>

        <div className="bg-white rounded-xl p-6 border border-gray-200">
          <div className="w-10 h-10 bg-yellow-100 rounded-lg flex items-center justify-center mb-3">
            <FlaskConical className="w-5 h-5 text-yellow-700" />
          </div>
          <p className="text-sm text-gray-600 mb-1">Posibles deficiencias</p>
          <p className="text-3xl font-bold text-gray-800">
            {
              analysisReports.filter(
                (r) => r.category === "Deficiencia nutricional"
              ).length
            }
          </p>
        </div>

        <div className="bg-white rounded-xl p-6 border border-gray-200">
          <div className="w-10 h-10 bg-green-100 rounded-lg flex items-center justify-center mb-3">
            <Leaf className="w-5 h-5 text-green-700" />
          </div>
          <p className="text-sm text-gray-600 mb-1">Hojas saludables</p>
          <p className="text-3xl font-bold text-gray-800">
            {analysisReports.filter((r) => r.category === "Saludable").length}
          </p>
        </div>
      </div>

      {/* Filtros */}
      <div className="bg-white rounded-xl p-6 border border-gray-200">
        <h3 className="text-lg font-semibold text-gray-800 mb-4">
          Buscar y filtrar reportes
        </h3>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Buscar resultado
            </label>
            <div className="relative">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
              <input
                type="text"
                value={searchTerm}
                onChange={(event) => setSearchTerm(event.target.value)}
                placeholder="Buscar análisis..."
                className="w-full pl-10 pr-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#2E7D32] focus:border-transparent outline-none"
              />
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Categoría
            </label>
            <select
              value={categoryFilter}
              onChange={(event) => setCategoryFilter(event.target.value)}
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#2E7D32] focus:border-transparent outline-none"
            >
              <option>Todas</option>
              <option>Enfermedad</option>
              <option>Deficiencia nutricional</option>
              <option>Saludable</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Desde
            </label>
            <div className="relative">
              <Calendar className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
              <input
                type="date"
                value={startDate}
                onChange={(event) => setStartDate(event.target.value)}
                className="w-full pl-10 pr-3 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#2E7D32] focus:border-transparent outline-none"
              />
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Hasta
            </label>
            <div className="relative">
              <Calendar className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
              <input
                type="date"
                value={endDate}
                onChange={(event) => setEndDate(event.target.value)}
                className="w-full pl-10 pr-3 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#2E7D32] focus:border-transparent outline-none"
              />
            </div>
          </div>
        </div>

        <div className="flex items-center gap-2 mt-4 text-sm text-gray-600">
          <Filter className="w-4 h-4" />
          {filteredReports.length} reporte(s) encontrado(s)
        </div>
      </div>

      {/* Historial */}
      <div className="bg-white rounded-xl border border-gray-200">
        <div className="p-6 border-b border-gray-200">
          <h3 className="text-lg font-semibold text-gray-800">
            Historial de análisis
          </h3>
          <p className="text-sm text-gray-600 mt-1">
            Resultados disponibles para consulta.
          </p>
        </div>

        <div className="divide-y divide-gray-200">
          {filteredReports.map((report) => (
            <div
              key={report.id}
              className="p-6 hover:bg-gray-50 transition-colors flex flex-col lg:flex-row lg:items-center justify-between gap-4"
            >
              <div className="flex items-center gap-4">
                <div className="w-12 h-12 bg-[#2E7D32]/10 rounded-lg flex items-center justify-center flex-shrink-0">
                  <FileText className="w-6 h-6 text-[#2E7D32]" />
                </div>

                <div>
                  <h4 className="font-semibold text-gray-800">
                    {report.name}
                  </h4>
                  <p className="text-sm text-gray-600 mt-1">
                    {report.result}
                  </p>

                  <div className="flex flex-wrap items-center gap-3 mt-2">
                    <span className="text-sm text-gray-500">
                      {report.date}
                    </span>
                    <span className="px-2 py-1 bg-gray-100 text-gray-700 rounded-full text-xs">
                      {report.category}
                    </span>
                    <span className="text-sm text-gray-600">
                      Confianza: {report.confidence}%
                    </span>
                  </div>
                </div>
              </div>

              <div className="flex flex-wrap gap-3">
                <button
                  type="button"
                  onClick={() => setSelectedReport(report)}
                  className="flex items-center gap-2 px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50 text-sm font-medium"
                >
                  <Eye className="w-4 h-4" />
                  Ver detalles
                </button>

                <button
                  type="button"
                  onClick={() => handleExport(report)}
                  className="flex items-center gap-2 px-4 py-2 bg-[#1976D2] text-white rounded-lg hover:bg-[#1565C0] text-sm font-medium"
                >
                  <Download className="w-4 h-4" />
                  Exportar
                </button>
              </div>
            </div>
          ))}

          {filteredReports.length === 0 && (
            <div className="p-10 text-center">
              <Search className="w-10 h-10 text-gray-400 mx-auto mb-3" />
              <p className="font-medium text-gray-800">
                No se encontraron reportes
              </p>
              <p className="text-sm text-gray-600 mt-1">
                Prueba con otro término, categoría o rango de fechas.
              </p>
            </div>
          )}
        </div>
      </div>

      {/* Modal de detalles */}
      {selectedReport && (
        <div className="fixed inset-0 z-50 bg-black/40 flex items-center justify-center p-4">
          <div className="bg-white rounded-xl border border-gray-200 w-full max-w-lg p-6">
            <div className="flex items-start justify-between gap-4 mb-5">
              <div>
                <h3 className="text-lg font-semibold text-gray-800">
                  Detalles del análisis
                </h3>
                <p className="text-sm text-gray-600 mt-1">
                  {selectedReport.date}
                </p>
              </div>

              <button
                type="button"
                onClick={() => setSelectedReport(null)}
                className="text-gray-500 hover:text-gray-800 text-xl"
                aria-label="Cerrar detalles"
              >
                ×
              </button>
            </div>

            <div className="space-y-4">
              <div>
                <p className="text-sm text-gray-600">Resultado</p>
                <p className="font-semibold text-gray-800">
                  {selectedReport.result}
                </p>
              </div>

              <div>
                <p className="text-sm text-gray-600">Categoría</p>
                <p className="font-medium text-gray-800">
                  {selectedReport.category}
                </p>
              </div>

              <div>
                <p className="text-sm text-gray-600">
                  Confianza del modelo
                </p>
                <p className="font-medium text-gray-800">
                  {selectedReport.confidence}%
                </p>
              </div>

              <div>
                <p className="text-sm text-gray-600">Estado</p>
                <p className="font-medium text-gray-800">
                  {selectedReport.status}
                </p>
              </div>
            </div>

            <button
              type="button"
              onClick={() => setSelectedReport(null)}
              className="mt-6 w-full px-5 py-3 bg-[#2E7D32] text-white rounded-lg hover:bg-[#1B5E20] transition-colors"
            >
              Cerrar
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
