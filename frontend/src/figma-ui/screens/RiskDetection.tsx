//Resultados de análisis
import {
  AlertTriangle,
  Bug,
  FlaskConical,
  CircleCheck,
  Image,
  Clock,
  ShieldCheck,
  FileSearch,
} from "lucide-react";

const resultCategories = [
  {
    id: 1,
    name: "Enfermedades detectadas",
    icon: Bug,
    color: "#d4183d",
    count: 34,
  },
  {
    id: 2,
    name: "Posibles deficiencias",
    icon: FlaskConical,
    color: "#FF9800",
    count: 18,
  },
  {
    id: 3,
    name: "Hojas saludables",
    icon: CircleCheck,
    color: "#2E7D32",
    count: 62,
  },
  {
    id: 4,
    name: "Imágenes analizadas",
    icon: Image,
    color: "#1976D2",
    count: 128,
  },
];

const results = [
  {
    id: 128,
    name: "Hoja de tomate #128",
    category: "Saludable",
    severity: "Saludable",
    confidence: 96,
    date: "Hace 15 minutos",
    description:
      "El modelo clasificó la imagen como una hoja saludable.",
    recommendation:
      "Mantener el seguimiento visual de la planta y las prácticas habituales de cultivo.",
  },
  {
    id: 127,
    name: "Hoja de tomate #127",
    category: "Enfermedad",
    severity: "Alta",
    confidence: 91,
    date: "Hace 1 hora",
    description:
      "Se identificaron patrones visuales compatibles con una enfermedad foliar.",
    recommendation:
      "Revisar la planta y otras hojas cercanas. Confirmar la causa antes de aplicar un tratamiento.",
  },
  {
    id: 126,
    name: "Hoja de tomate #126",
    category: "Deficiencia nutricional",
    severity: "Media",
    confidence: 84,
    date: "Hace 3 horas",
    description:
      "Se identificaron síntomas visuales compatibles con una posible deficiencia nutricional.",
    recommendation:
      "Evaluar las condiciones de cultivo y, si es necesario, realizar una evaluación nutricional antes de corregir la fertilización.",
  },
  {
    id: 125,
    name: "Hoja de tomate #125",
    category: "Enfermedad",
    severity: "Media",
    confidence: 88,
    date: "Ayer",
    description:
      "El modelo encontró características visuales asociadas con una posible enfermedad foliar.",
    recommendation:
      "Inspeccionar la planta y comparar los síntomas con otras hojas para determinar si requieren una evaluación adicional.",
  },
];

const getSeverityColor = (severity: string) => {
  switch (severity) {
    case "Alta":
      return "bg-red-500 text-white";
    case "Media":
      return "bg-yellow-500 text-white";
    case "Baja":
      return "bg-blue-500 text-white";
    case "Saludable":
      return "bg-green-500 text-white";
    default:
      return "bg-gray-500 text-white";
  }
};

const getSeverityBorder = (severity: string) => {
  switch (severity) {
    case "Alta":
      return "border-red-500";
    case "Media":
      return "border-yellow-500";
    case "Baja":
      return "border-blue-500";
    case "Saludable":
      return "border-green-500";
    default:
      return "border-gray-500";
  }
};

export default function Results() {
  return (
    <div className="space-y-6">
      {/* Encabezado */}
      <div>
        <h1 className="text-2xl font-bold text-gray-800">
          Resultados de análisis
        </h1>
        <p className="text-gray-600 mt-1">
          Consulta los resultados de la detección de
          enfermedades y posibles deficiencias nutricionales en
          hojas de tomate.
        </p>
      </div>

      {/* Categorías de resultados */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {resultCategories.map((category) => {
          const Icon = category.icon;

          return (
            <div
              key={category.id}
              className="bg-white rounded-xl p-6 border border-gray-200 hover:shadow-lg transition-shadow cursor-pointer"
            >
              <div
                className="w-12 h-12 rounded-lg flex items-center justify-center mb-4"
                style={{
                  backgroundColor: `${category.color}20`,
                }}
              >
                <Icon
                  className="w-6 h-6"
                  style={{ color: category.color }}
                />
              </div>

              <h3 className="text-sm text-gray-600 mb-1">
                {category.name}
              </h3>

              <p className="text-2xl font-bold text-gray-800">
                {category.count}
              </p>
            </div>
          );
        })}
      </div>

      {/* Resumen de resultados por clasificación */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-red-50 rounded-xl p-6 border border-red-200">
          <p className="text-sm text-gray-600 mb-1">
            Resultados de enfermedad
          </p>
          <p className="text-3xl font-bold text-red-600">34</p>
        </div>

        <div className="bg-orange-50 rounded-xl p-6 border border-orange-200">
          <p className="text-sm text-gray-600 mb-1">
            Posibles deficiencias
          </p>
          <p className="text-3xl font-bold text-orange-600">
            18
          </p>
        </div>

        <div className="bg-green-50 rounded-xl p-6 border border-green-200">
          <p className="text-sm text-gray-600 mb-1">
            Hojas saludables
          </p>
          <p className="text-3xl font-bold text-green-600">
            62
          </p>
        </div>

        <div className="bg-blue-50 rounded-xl p-6 border border-blue-200">
          <p className="text-sm text-gray-600 mb-1">
            Total de imágenes
          </p>
          <p className="text-3xl font-bold text-blue-600">
            128
          </p>
        </div>
      </div>

      {/* Listado de resultados */}
      <div className="bg-white rounded-xl border border-gray-200">
        <div className="p-6 border-b border-gray-200">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-lg bg-green-100 flex items-center justify-center">
              <FileSearch className="w-5 h-5 text-[#2E7D32]" />
            </div>

            <div>
              <h3 className="text-lg font-semibold text-gray-800">
                Historial de resultados
              </h3>
              <p className="text-sm text-gray-500 mt-1">
                Clasificaciones y recomendaciones de ejemplo
              </p>
            </div>
          </div>
        </div>

        <div className="divide-y divide-gray-200">
          {results.map((result) => (
            <div
              key={result.id}
              className={`p-6 border-l-4 ${getSeverityBorder(
                result.severity,
              )}`}
            >
              <div className="flex items-start justify-between mb-4 gap-3">
                <div className="flex-1 min-w-0">
                  <div className="flex flex-wrap items-center gap-3 mb-2">
                    <h4 className="text-lg font-semibold text-gray-800">
                      {result.name}
                    </h4>

                    <span
                      className={`px-3 py-1 rounded-full text-xs font-medium ${getSeverityColor(
                        result.severity,
                      )}`}
                    >
                      {result.severity}
                    </span>

                    <span className="px-3 py-1 rounded-full text-xs font-medium bg-gray-100 text-gray-700">
                      {result.category}
                    </span>
                  </div>

                  <p className="text-sm text-gray-600">
                    {result.description}
                  </p>

                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mt-4 mb-3">
                    <div>
                      <p className="text-sm text-gray-600 mb-1">
                        Confianza del modelo
                      </p>

                      <div className="flex items-center gap-2">
                        <div className="flex-1 bg-gray-200 rounded-full h-2">
                          <div
                            className="bg-blue-500 h-2 rounded-full"
                            style={{
                              width: `${result.confidence}%`,
                            }}
                          />
                        </div>

                        <span className="text-sm font-medium text-gray-800">
                          {result.confidence}%
                        </span>
                      </div>
                    </div>

                    <div>
                      <p className="text-sm text-gray-600 mb-1">
                        Clasificación
                      </p>
                      <p className="text-sm font-medium text-gray-800">
                        {result.category}
                      </p>
                    </div>

                    <div>
                      <p className="text-sm text-gray-600 mb-1">
                        Fecha del análisis
                      </p>
                      <p className="text-sm font-medium text-gray-800 flex items-center gap-2">
                        <Clock className="w-4 h-4 text-gray-500" />
                        {result.date}
                      </p>
                    </div>
                  </div>
                </div>
              </div>

              <div className="bg-gray-50 rounded-lg p-4">
                <p className="text-sm font-medium text-gray-700 mb-2 flex items-center gap-2">
                  {result.severity === "Saludable" ? (
                    <CircleCheck className="w-4 h-4 text-green-600" />
                  ) : (
                    <AlertTriangle className="w-4 h-4" />
                  )}
                  Orientación recomendada:
                </p>

                <p className="text-sm text-gray-600">
                  {result.recommendation}
                </p>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Nota informativa */}
      <div className="bg-blue-50 border border-blue-100 rounded-xl p-4 flex items-start gap-3">
        <ShieldCheck className="w-5 h-5 text-blue-600 shrink-0 mt-0.5" />
        <p className="text-sm text-gray-600">
          Los resultados de la clasificación visual sirven como
          orientación. La confianza del modelo no equivale a una
          probabilidad clínica confirmada y los síntomas pueden
          tener distintas causas.
        </p>
      </div>
    </div>
  );
}