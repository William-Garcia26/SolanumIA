
import {
  Image,
  ScanSearch,
  CircleCheck,
  Leaf,
  AlertTriangle,
  FlaskConical,
  TrendingUp,
  TrendingDown,
  Clock,
  ArrowRight,
} from "lucide-react";
import {
  AreaChart,
  Area,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";
import { Link } from "react-router";

const statsCards = [
  {
    title: "Imágenes analizadas",
    value: "128",
    change: "+12",
    trend: "up",
    icon: Image,
    color: "#1976D2",
  },
  {
    title: "Enfermedades detectadas",
    value: "34",
    change: "+5",
    trend: "up",
    icon: ScanSearch,
    color: "#d4183d",
  },
  {
    title: "Hojas saludables",
    value: "62",
    change: "+8",
    trend: "up",
    icon: CircleCheck,
    color: "#2E7D32",
  },
  {
    title: "Posibles deficiencias",
    value: "18",
    change: "+3",
    trend: "up",
    icon: FlaskConical,
    color: "#FF9800",
  },
  {
    title: "Cultivos registrados",
    value: "12",
    change: "+2",
    trend: "up",
    icon: Leaf,
    color: "#4CAF50",
  },
];

const analysisData = [
  { day: "Lun", analyses: 8 },
  { day: "Mar", analyses: 12 },
  { day: "Mié", analyses: 10 },
  { day: "Jue", analyses: 16 },
  { day: "Vie", analyses: 14 },
  { day: "Sáb", analyses: 20 },
  { day: "Dom", analyses: 17 },
];

const resultsData = [
  { category: "Saludables", total: 62 },
  { category: "Enfermedades", total: 34 },
  { category: "Deficiencias", total: 18 },
  { category: "Otros", total: 14 },
];

const recentAnalyses = [
  {
    id: 1,
    title: "Análisis de hoja #128",
    description: "La imagen fue clasificada como hoja saludable.",
    result: "Hoja saludable",
    category: "healthy",
    time: "Hace 15 minutos",
    confidence: "96%",
  },
  {
    id: 2,
    title: "Análisis de hoja #127",
    description:
      "El modelo identificó patrones compatibles con una enfermedad foliar.",
    result: "Posible enfermedad",
    category: "disease",
    time: "Hace 1 hora",
    confidence: "91%",
  },
  {
    id: 3,
    title: "Análisis de hoja #126",
    description:
      "Se identificaron síntomas visuales compatibles con una posible deficiencia nutricional.",
    result: "Posible deficiencia",
    category: "deficiency",
    time: "Hace 3 horas",
    confidence: "84%",
  },
];

export default function MainDashboard() {
  return (
    <div className="space-y-7 pb-8">
     

      {/* Acceso destacado al análisis */}
      <section className="relative overflow-hidden rounded-2xl border border-[#DCE8D9] bg-gradient-to-br from-[#EDF5EC] via-[#F7F8F0] to-[#E5F0E8] p-6 sm:p-8">
        <div className="relative z-10 max-w-2xl">
          <span className="inline-flex items-center gap-2 rounded-full border border-[#D5E4D3] bg-white/80 px-3 py-1.5 text-xs font-semibold text-[#2E7D32]">
            <Leaf className="h-4 w-4" />
            ANÁLISIS DE HOJAS DE TOMATE
          </span>

          <h2 className="mt-4 text-xl font-bold leading-snug text-gray-800 sm:text-2xl">
            Cuidá tu cultivo desde la primera señal
          </h2>

          <p className="mt-2 max-w-xl text-sm leading-6 text-gray-600">
            Cargá una fotografía de una hoja para obtener una clasificación
            preliminar de posibles enfermedades o deficiencias nutricionales.
          </p>

          <Link
            to="/dashboard/crops"
            className="mt-5 inline-flex items-center gap-2 rounded-lg bg-[#2E7D32] px-4 py-3 text-sm font-semibold text-white transition hover:bg-[#256628]"
          >
            <Image className="h-4 w-4" />
            Seleccionar imagen
            <ArrowRight className="h-4 w-4" />
          </Link>

          <p className="mt-3 text-xs leading-5 text-gray-500">
            Las predicciones son orientativas y no sustituyen una evaluación
            agronómica.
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

      {/* Tarjetas de estadísticas */}
      <section>
        <div className="mb-4 flex flex-wrap items-end justify-between gap-2">
          <div>
            <h2 className="text-lg font-bold text-gray-800">
              Resumen de actividad
            </h2>
            <p className="mt-1 text-sm text-gray-500">
              Indicadores generales de la plataforma.
            </p>
          </div>

          <span className="rounded-lg bg-[#F3F5EF] px-3 py-1.5 text-xs text-gray-500">
            Datos de demostración
          </span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
          {statsCards.map((stat) => {
            const Icon = stat.icon;
            const TrendIcon =
              stat.trend === "up" ? TrendingUp : TrendingDown;

            return (
              <div
                key={stat.title}
                className="min-w-0 rounded-xl border border-gray-200 bg-white p-5 transition duration-200 hover:-translate-y-0.5 hover:shadow-md"
              >
                <div className="mb-4 flex items-start justify-between gap-2">
                  <div
                    className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl"
                    style={{
                      backgroundColor: `${stat.color}18`,
                    }}
                  >
                    <Icon
                      className="h-6 w-6"
                      style={{ color: stat.color }}
                    />
                  </div>

                  <div
                    className={`flex items-center gap-1 rounded-full px-2 py-1 text-xs font-medium ${
                      stat.trend === "up"
                        ? "bg-green-50 text-green-700"
                        : "bg-red-50 text-red-600"
                    }`}
                  >
                    <TrendIcon className="h-3.5 w-3.5" />
                    <span>{stat.change}</span>
                  </div>
                </div>

                <h3 className="text-sm leading-5 text-gray-500">
                  {stat.title}
                </h3>

                <p className="mt-2 text-3xl font-bold tracking-tight text-gray-800">
                  {stat.value}
                </p>

                <p className="mt-2 text-xs leading-5 text-gray-400">
                  Indicador de ejemplo
                </p>
              </div>
            );
          })}
        </div>
      </section>

      {/* Gráficos de actividad y resultados */}
      <div className="grid min-w-0 grid-cols-1 gap-5 lg:grid-cols-2">
        {/* Actividad de análisis */}
        <div className="min-w-0 rounded-xl border border-gray-200 bg-white p-5 sm:p-6">
          <div className="mb-4 flex items-center justify-between gap-3">
            <div>
              <h3 className="text-lg font-semibold text-gray-800">
                Actividad de análisis
              </h3>
              <p className="mt-1 text-sm text-gray-500">
                Imágenes procesadas durante la semana
              </p>
            </div>

            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-[#EAF3E9]">
              <ScanSearch className="h-5 w-5 text-[#2E7D32]" />
            </div>
          </div>

          <div className="h-[250px] min-w-0">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart
                data={analysisData}
                margin={{ top: 8, right: 8, left: -20, bottom: 0 }}
              >
                <defs>
                  <linearGradient
                    id="analysisGradient"
                    x1="0"
                    y1="0"
                    x2="0"
                    y2="1"
                  >
                    <stop
                      offset="0%"
                      stopColor="#2E7D32"
                      stopOpacity={0.22}
                    />
                    <stop
                      offset="100%"
                      stopColor="#2E7D32"
                      stopOpacity={0.01}
                    />
                  </linearGradient>
                </defs>

                <CartesianGrid
                  strokeDasharray="3 3"
                  stroke="#EDF0E9"
                  vertical={false}
                />

                <XAxis
                  dataKey="day"
                  axisLine={false}
                  tickLine={false}
                  tick={{ fill: "#7C857B", fontSize: 12 }}
                  dy={8}
                />

                <YAxis
                  stroke="#7C857B"
                  allowDecimals={false}
                  axisLine={false}
                  tickLine={false}
                  tick={{ fill: "#7C857B", fontSize: 12 }}
                />

                <Tooltip
                  contentStyle={{
                    borderRadius: 12,
                    border: "1px solid #E5E9E1",
                    boxShadow: "0 6px 20px rgba(0,0,0,0.06)",
                    fontSize: 12,
                  }}
                  formatter={(value) => [value, "Imágenes analizadas"]}
                />

                <Area
                  type="monotone"
                  dataKey="analyses"
                  name="Imágenes analizadas"
                  stroke="#2E7D32"
                  strokeWidth={2.5}
                  fill="url(#analysisGradient)"
                  activeDot={{ r: 5 }}
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>

          <p className="mt-2 text-xs text-gray-400">
            Actividad ilustrativa pendiente de conexión con los registros reales.
          </p>
        </div>

        {/* Distribución de resultados */}
        <div className="min-w-0 rounded-xl border border-gray-200 bg-white p-5 sm:p-6">
          <div className="mb-4 flex items-center justify-between gap-3">
            <div>
              <h3 className="text-lg font-semibold text-gray-800">
                Resultados de los análisis
              </h3>
              <p className="mt-1 text-sm text-gray-500">
                Clasificación de las imágenes procesadas
              </p>
            </div>

            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-[#EAF3E9]">
              <Leaf className="h-5 w-5 text-[#2E7D32]" />
            </div>
          </div>

          <div className="h-[250px] min-w-0">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={resultsData}
                margin={{ top: 8, right: 8, left: -20, bottom: 4 }}
              >
                <CartesianGrid
                  strokeDasharray="3 3"
                  stroke="#EDF0E9"
                  vertical={false}
                />

                <XAxis
                  dataKey="category"
                  stroke="#7C857B"
                  tick={{ fontSize: 11 }}
                  interval={0}
                  axisLine={false}
                  tickLine={false}
                />

                <YAxis
                  stroke="#7C857B"
                  allowDecimals={false}
                  axisLine={false}
                  tickLine={false}
                  tick={{ fontSize: 12 }}
                />

                <Tooltip
                  contentStyle={{
                    borderRadius: 12,
                    border: "1px solid #E5E9E1",
                    fontSize: 12,
                  }}
                  formatter={(value) => [value, "Cantidad de análisis"]}
                />

                <Bar
                  dataKey="total"
                  name="Cantidad de análisis"
                  fill="#2E7D32"
                  radius={[7, 7, 0, 0]}
                  maxBarSize={44}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>

          <p className="mt-2 text-xs text-gray-400">
            La clasificación depende de las categorías disponibles en el modelo.
          </p>
        </div>
      </div>

      {/* Análisis recientes y resumen */}
      <div className="grid min-w-0 grid-cols-1 gap-5 lg:grid-cols-3">
        {/* Historial reciente */}
        <div className="min-w-0 rounded-xl border border-gray-200 bg-white p-5 sm:p-6 lg:col-span-2">
          <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
            <div>
              <h3 className="text-lg font-semibold text-gray-800">
                Análisis recientes
              </h3>
              <p className="mt-1 text-sm text-gray-500">
                Últimos resultados procesados por la IA
              </p>
            </div>

            <Link
              to="/dashboard/risks"
              className="flex items-center gap-1 rounded-lg px-3 py-2 text-sm font-medium text-[#2E7D32] transition hover:bg-[#F0F6EF]"
            >
              Ver historial
              <ArrowRight className="h-4 w-4" />
            </Link>
          </div>

          <div className="space-y-3">
            {recentAnalyses.map((analysis) => (
              <div
                key={analysis.id}
                className="flex flex-col gap-3 rounded-xl border border-gray-100 p-4 transition-colors hover:bg-gray-50 sm:flex-row sm:items-start"
              >
                <div
                  className={`flex h-10 w-10 shrink-0 items-center justify-center rounded-lg ${
                    analysis.category === "healthy"
                      ? "bg-green-100 text-green-700"
                      : analysis.category === "disease"
                      ? "bg-red-100 text-red-600"
                      : "bg-orange-100 text-orange-600"
                  }`}
                >
                  {analysis.category === "healthy" ? (
                    <CircleCheck className="h-5 w-5" />
                  ) : analysis.category === "disease" ? (
                    <AlertTriangle className="h-5 w-5" />
                  ) : (
                    <FlaskConical className="h-5 w-5" />
                  )}
                </div>

                <div className="min-w-0 flex-1">
                  <h4 className="text-sm font-semibold text-gray-800">
                    {analysis.title}
                  </h4>

                  <p className="mt-1 text-sm leading-5 text-gray-500">
                    {analysis.description}
                  </p>

                  <div className="mt-3 flex flex-wrap items-center gap-x-3 gap-y-2">
                    <span
                      className={`rounded-full px-2.5 py-1 text-xs font-medium ${
                        analysis.category === "healthy"
                          ? "bg-green-50 text-green-700"
                          : analysis.category === "disease"
                          ? "bg-red-50 text-red-600"
                          : "bg-orange-50 text-orange-600"
                      }`}
                    >
                      {analysis.result}
                    </span>

                    <span className="flex items-center gap-1 text-xs text-gray-500">
                      <Clock className="h-3.5 w-3.5" />
                      {analysis.time}
                    </span>
                  </div>
                </div>

                <div className="flex shrink-0 items-center justify-between gap-3 border-t border-gray-100 pt-3 sm:flex-col sm:items-end sm:border-0 sm:pt-0">
                  <span className="text-xs text-gray-500">Confianza</span>
                  <span className="text-sm font-bold text-gray-800">
                    {analysis.confidence}
                  </span>
                </div>
              </div>
            ))}
          </div>

          <p className="mt-4 text-xs leading-5 text-gray-400">
            Registros de demostración. La confianza indica la estimación del
            modelo, no una garantía de diagnóstico correcto.
          </p>
        </div>

        {/* Acceso rápido y resumen */}
        <div className="space-y-5">
         

          <div className="rounded-xl border border-gray-200 bg-white p-5 sm:p-6">
            <h3 className="mb-4 text-base font-semibold text-gray-800">
              Resumen de resultados
            </h3>

            {[
              {
                label: "Hojas saludables",
                value: 62,
                color: "bg-green-500",
              },
              {
                label: "Posibles enfermedades",
                value: 34,
                color: "bg-red-500",
              },
              {
                label: "Posibles deficiencias",
                value: 18,
                color: "bg-orange-500",
              },
            ].map((item) => (
              <div key={item.label} className="mb-5 last:mb-0">
                <div className="mb-2 flex justify-between gap-2 text-sm">
                  <span className="text-gray-500">{item.label}</span>
                  <span className="font-semibold text-gray-800">
                    {item.value}
                  </span>
                </div>

                <div className="h-2 w-full overflow-hidden rounded-full bg-gray-100">
                  <div
                    className={`h-full rounded-full ${item.color}`}
                    style={{
                      width: `${(item.value / 128) * 100}%`,
                    }}
                  />
                </div>
              </div>
            ))}

            <p className="mt-4 text-xs text-gray-400">
              Datos ilustrativos.
            </p>
          </div>
        </div>
      </div>

      <p className="border-t border-gray-200 pt-5 text-center text-xs leading-5 text-gray-400">
        Solenum AI · Plataforma de apoyo para la identificación visual de
        enfermedades y posibles deficiencias nutricionales del tomate.
      </p>
    </div>
  );
}
