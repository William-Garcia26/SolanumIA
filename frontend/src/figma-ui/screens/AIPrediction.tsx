
import { useState } from "react";
import {
  AlertTriangle,
  Camera,
  CheckCircle,
  ChevronRight,
  Droplets,
  Leaf,
  ShieldCheck,
} from "lucide-react";

const recommendations = [
  {
    id: 1,
    title: "Tomar fotografías de buena calidad",
    category: "Fotografía",
    description:
      "Una imagen clara permite observar mejor las características visibles de una hoja.",
    icon: Camera,
    actions: [
      "Utiliza iluminación natural y evita sombras fuertes.",
      "Procura que la hoja esté completamente enfocada.",
      "Incluye la hoja completa en la fotografía.",
      "Evita fondos que dificulten distinguir sus detalles.",
    ],
  },
  {
    id: 2,
    title: "Observar cambios en las hojas",
    category: "Monitoreo",
    description:
      "La observación frecuente puede ayudar a identificar cambios que requieren atención.",
    icon: Leaf,
    actions: [
      "Revisa periódicamente el aspecto de las hojas.",
      "Observa si aparecen manchas, deformaciones o cambios de color.",
      "Compara distintas hojas de la misma planta.",
      "Consulta con un especialista agrícola si identificas síntomas preocupantes.",
    ],
  },
  {
    id: 3,
    title: "Mantener buenas prácticas de cultivo",
    category: "Prevención",
    description:
      "El cuidado del cultivo depende de sus condiciones de suelo, agua y ambiente.",
    icon: Droplets,
    actions: [
      "Revisa las condiciones de riego y drenaje.",
      "Evita aplicar fertilizantes sin conocer las necesidades del cultivo.",
      "Mantén limpias las herramientas utilizadas en las plantas.",
      "Solicita orientación técnica antes de aplicar tratamientos.",
    ],
  },
];

const categories = [
  "Todas",
  "Fotografía",
  "Monitoreo",
  "Prevención",
];

export default function Recommendations() {
  const [selectedCategory, setSelectedCategory] =
    useState("Todas");

  const [expandedId, setExpandedId] =
    useState<number | null>(1);

  const filteredRecommendations =
    selectedCategory === "Todas"
      ? recommendations
      : recommendations.filter(
          (item) => item.category === selectedCategory
        );

  return (
    <section className="space-y-6">
      {/* Encabezado */}
      <div>
        <h1 className="text-2xl font-bold text-gray-800">
          Recomendaciones
        </h1>

        <p className="mt-1 text-gray-600">
          Consulta orientaciones generales para observar
          y cuidar tus plantas de tomate.
        </p>
      </div>

      {/* Aviso importante */}
      <div className="flex items-start gap-3 rounded-xl border border-amber-200 bg-amber-50 p-5">
        <AlertTriangle className="mt-0.5 h-5 w-5 shrink-0 text-amber-600" />

        <div>
          <h2 className="font-semibold text-amber-900">
            Información general
          </h2>

          <p className="mt-1 text-sm text-amber-800">
            Estas recomendaciones no provienen del análisis
            de una fotografía. SolanumIA todavía no realiza
            diagnósticos agrícolas mediante inteligencia
            artificial.
          </p>
        </div>
      </div>

      {/* Tarjetas de resumen */}
      <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
        <div className="rounded-xl border border-gray-200 bg-white p-6">
          <div className="mb-4 flex h-12 w-12 items-center justify-center rounded-lg bg-green-100">
            <Camera className="h-6 w-6 text-green-700" />
          </div>

          <p className="text-sm text-gray-600">
            Fotografía
          </p>

          <p className="mt-1 font-semibold text-gray-800">
            Captura de imágenes
          </p>
        </div>

        <div className="rounded-xl border border-gray-200 bg-white p-6">
          <div className="mb-4 flex h-12 w-12 items-center justify-center rounded-lg bg-blue-100">
            <Leaf className="h-6 w-6 text-blue-700" />
          </div>

          <p className="text-sm text-gray-600">
            Monitoreo
          </p>

          <p className="mt-1 font-semibold text-gray-800">
            Observación de hojas
          </p>
        </div>

        <div className="rounded-xl border border-gray-200 bg-white p-6">
          <div className="mb-4 flex h-12 w-12 items-center justify-center rounded-lg bg-amber-100">
            <ShieldCheck className="h-6 w-6 text-amber-700" />
          </div>

          <p className="text-sm text-gray-600">
            Prevención
          </p>

          <p className="mt-1 font-semibold text-gray-800">
            Buenas prácticas
          </p>
        </div>
      </div>

      {/* Filtros */}
      <div className="rounded-xl border border-gray-200 bg-white p-6">
        <h2 className="mb-4 text-lg font-semibold text-gray-800">
          Filtrar recomendaciones
        </h2>

        <div className="flex flex-wrap gap-3">
          {categories.map((category) => (
            <button
              key={category}
              type="button"
              aria-pressed={selectedCategory === category}
              onClick={() => setSelectedCategory(category)}
              className={`rounded-lg border px-4 py-2 text-sm transition-colors ${
                selectedCategory === category
                  ? "border-[#2E7D32] bg-[#2E7D32] text-white"
                  : "border-gray-300 bg-white text-gray-700 hover:bg-gray-50"
              }`}
            >
              {category}
            </button>
          ))}
        </div>
      </div>

      {/* Listado */}
      <div className="space-y-4">
        {filteredRecommendations.map((item) => {
          const Icon = item.icon;
          const isExpanded = expandedId === item.id;

          return (
            <div
              key={item.id}
              className="overflow-hidden rounded-xl border border-gray-200 bg-white"
            >
              <div className="p-6">
                <div className="flex items-start gap-4">
                  <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-lg bg-green-100">
                    <Icon className="h-6 w-6 text-[#2E7D32]" />
                  </div>

                  <div className="min-w-0 flex-1">
                    <span className="rounded-full bg-green-100 px-3 py-1 text-xs font-medium text-green-800">
                      {item.category}
                    </span>

                    <h3 className="mt-3 text-lg font-semibold text-gray-800">
                      {item.title}
                    </h3>

                    <p className="mt-2 text-sm text-gray-600">
                      {item.description}
                    </p>

                    <button
                      type="button"
                      aria-expanded={isExpanded}
                      onClick={() =>
                        setExpandedId(isExpanded ? null : item.id)
                      }
                      className="mt-4 flex items-center gap-2 text-sm font-medium text-[#2E7D32] hover:underline"
                    >
                      {isExpanded
                        ? "Ocultar recomendaciones"
                        : "Ver recomendaciones"}

                      <ChevronRight
                        className={`h-4 w-4 transition-transform ${
                          isExpanded ? "rotate-90" : ""
                        }`}
                      />
                    </button>
                  </div>
                </div>

                {isExpanded && (
                  <div className="mt-5 rounded-lg bg-gray-50 p-5">
                    <h4 className="mb-3 font-semibold text-gray-800">
                      Acciones sugeridas
                    </h4>

                    <div className="space-y-3">
                      {item.actions.map((action) => (
                        <div
                          key={action}
                          className="flex items-start gap-3"
                        >
                          <CheckCircle className="mt-0.5 h-5 w-5 shrink-0 text-[#2E7D32]" />

                          <p className="text-sm text-gray-700">
                            {action}
                          </p>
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

      {/* Nota final */}
      <div className="flex items-start gap-3 rounded-xl border border-blue-200 bg-blue-50 p-5">
        <ShieldCheck className="mt-0.5 h-5 w-5 shrink-0 text-blue-700" />

        <p className="text-sm text-blue-800">
          Estas orientaciones son educativas y no sustituyen
          la evaluación de un técnico o ingeniero agrónomo.
          No apliques tratamientos únicamente con base
          en esta información.
        </p>
      </div>
    </section>
  );
}
