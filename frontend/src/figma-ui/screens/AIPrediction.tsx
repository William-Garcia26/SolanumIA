//Recomendaciones de cuidado
import {
  Leaf,
  FlaskConical,
  CheckCircle,
  AlertTriangle,
  ChevronRight,
  ShieldCheck,
} from "lucide-react";
import { useState } from "react";

const recommendations = [
  {
    id: 1,
    title: "Revisar posibles signos de tizón temprano",
    category: "Posible enfermedad",
    severity: "Alta prioridad",
    color: "orange",
    icon: AlertTriangle,
    result: "Manchas oscuras o circulares en las hojas",
    actions: [
      "Inspeccionar las hojas cercanas para identificar otros síntomas.",
      "Retirar las hojas afectadas si se confirma que están enfermas, evitando propagar la infección.",
      "Consultar a un especialista agrícola para confirmar el diagnóstico.",
    ],
  },
  {
    id: 2,
    title: "Verificar posible deficiencia de nitrógeno",
    category: "Deficiencia nutricional",
    severity: "Prioridad media",
    color: "yellow",
    icon: FlaskConical,
    result: "Amarillamiento de las hojas, especialmente las más antiguas",
    actions: [
      "Observar si el amarillamiento aparece en otras hojas de la planta.",
      "Revisar las condiciones del suelo y el manejo de la fertilización.",
      "Realizar un análisis de suelo antes de aplicar fertilizantes.",
    ],
  },
  {
    id: 3,
    title: "Mantener seguimiento del estado de las hojas",
    category: "Prevención",
    severity: "Preventiva",
    color: "green",
    icon: ShieldCheck,
    result: "No se observan señales claras de alteración en la imagen",
    actions: [
      "Continuar revisando periódicamente las hojas.",
      "Evitar el exceso de riego y procurar un buen drenaje.",
      "Tomar nuevas fotografías si aparecen manchas o cambios de color.",
    ],
  },
];

export default function Recommendations() {
  const [selectedCategory, setSelectedCategory] = useState("Todas");
  const [expandedId, setExpandedId] = useState<number | null>(1);

  const filteredRecommendations =
    selectedCategory === "Todas"
      ? recommendations
      : recommendations.filter(
          (item) => item.category === selectedCategory
        );

  const categoryStyles: Record<string, string> = {
    orange: "bg-orange-100 text-orange-700",
    yellow: "bg-yellow-100 text-yellow-700",
    green: "bg-green-100 text-green-700",
  };

  return (
    <div className="space-y-6">
      {/* Encabezado */}
      <div>
        <h1 className="text-2xl font-bold text-gray-800">
          Recomendaciones
        </h1>
        <p className="text-gray-600 mt-1">
          Consulta acciones sugeridas para el cuidado de tus plantas de tomate.
        </p>
      </div>

      {/* Resumen */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-white rounded-xl p-6 border border-gray-200">
          <div className="w-12 h-12 rounded-lg bg-orange-100 flex items-center justify-center mb-4">
            <AlertTriangle className="w-6 h-6 text-orange-600" />
          </div>
          <p className="text-sm text-gray-600 mb-1">
            Atención prioritaria
          </p>
          <p className="text-3xl font-bold text-gray-800">1</p>
        </div>

        <div className="bg-white rounded-xl p-6 border border-gray-200">
          <div className="w-12 h-12 rounded-lg bg-yellow-100 flex items-center justify-center mb-4">
            <FlaskConical className="w-6 h-6 text-yellow-700" />
          </div>
          <p className="text-sm text-gray-600 mb-1">
            Recomendaciones nutricionales
          </p>
          <p className="text-3xl font-bold text-gray-800">1</p>
        </div>

        <div className="bg-white rounded-xl p-6 border border-gray-200">
          <div className="w-12 h-12 rounded-lg bg-green-100 flex items-center justify-center mb-4">
            <CheckCircle className="w-6 h-6 text-green-700" />
          </div>
          <p className="text-sm text-gray-600 mb-1">
            Acciones preventivas
          </p>
          <p className="text-3xl font-bold text-gray-800">1</p>
        </div>
      </div>

      {/* Filtro */}
      <div className="bg-white rounded-xl p-6 border border-gray-200">
        <h3 className="text-lg font-semibold text-gray-800 mb-4">
          Filtrar recomendaciones
        </h3>

        <div className="flex flex-wrap gap-3">
          {[
            "Todas",
            "Posible enfermedad",
            "Deficiencia nutricional",
            "Prevención",
          ].map((category) => (
            <button
              key={category}
              type="button"
              onClick={() => setSelectedCategory(category)}
              className={`px-4 py-2 rounded-lg border text-sm transition-colors ${
                selectedCategory === category
                  ? "bg-[#2E7D32] text-white border-[#2E7D32]"
                  : "bg-white text-gray-700 border-gray-300 hover:bg-gray-50"
              }`}
            >
              {category}
            </button>
          ))}
        </div>
      </div>

      {/* Lista de recomendaciones */}
      <div className="space-y-4">
        {filteredRecommendations.map((item) => {
          const Icon = item.icon;
          const isExpanded = expandedId === item.id;

          return (
            <div
              key={item.id}
              className="bg-white rounded-xl border border-gray-200 overflow-hidden"
            >
              <div className="p-6">
                <div className="flex items-start gap-4">
                  <div className="w-12 h-12 rounded-lg bg-[#2E7D32]/10 flex items-center justify-center flex-shrink-0">
                    <Icon className="w-6 h-6 text-[#2E7D32]" />
                  </div>

                  <div className="flex-1 min-w-0">
                    <div className="flex flex-wrap items-center gap-2 mb-2">
                      <span
                        className={`px-3 py-1 rounded-full text-xs font-medium ${
                          categoryStyles[item.color]
                        }`}
                      >
                        {item.severity}
                      </span>

                      <span className="px-3 py-1 rounded-full text-xs font-medium bg-gray-100 text-gray-700">
                        {item.category}
                      </span>
                    </div>

                    <h3 className="text-lg font-semibold text-gray-800">
                      {item.title}
                    </h3>

                    <p className="text-sm text-gray-600 mt-2">
                      {item.result}
                    </p>

                    <button
                      type="button"
                      onClick={() =>
                        setExpandedId(isExpanded ? null : item.id)
                      }
                      className="flex items-center gap-2 mt-4 text-[#2E7D32] font-medium text-sm hover:underline"
                    >
                      {isExpanded
                        ? "Ocultar recomendaciones"
                        : "Ver recomendaciones"}
                      <ChevronRight
                        className={`w-4 h-4 transition-transform ${
                          isExpanded ? "rotate-90" : ""
                        }`}
                      />
                    </button>
                  </div>
                </div>

                {isExpanded && (
                  <div className="mt-5 bg-gray-50 rounded-lg p-5">
                    <h4 className="font-semibold text-gray-800 mb-3">
                      Acciones sugeridas
                    </h4>

                    <div className="space-y-3">
                      {item.actions.map((action, index) => (
                        <div
                          key={index}
                          className="flex items-start gap-3"
                        >
                          <CheckCircle className="w-5 h-5 text-[#2E7D32] mt-0.5 flex-shrink-0" />
                          <p className="text-sm text-gray-700">{action}</p>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>
          );
        })}
      </div>

      {/* Nota informativa */}
      <div className="bg-blue-50 rounded-xl p-5 border border-blue-200 flex items-start gap-3">
        <Leaf className="w-5 h-5 text-blue-700 mt-0.5 flex-shrink-0" />
        <div>
          <h3 className="font-semibold text-blue-900">
            Importante
          </h3>
          <p className="text-sm text-blue-800 mt-1">
            Las recomendaciones son orientativas. Los síntomas visuales pueden
            tener distintas causas; confirma el diagnóstico antes de aplicar
            tratamientos o fertilizantes.
          </p>
        </div>
      </div>
    </div>
  );
}
