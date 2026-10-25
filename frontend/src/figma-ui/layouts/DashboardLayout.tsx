import { Outlet, useNavigate, useLocation } from "react-router-dom";
import {
  Home,

  Sprout,
  Radio,

  Brain,
  FileText,
  User,
  Settings,
  Menu,
  X,
  Leaf,
} from "lucide-react";
import { useState } from "react";

const menuItems = [
  { icon: Home, label: "Principal", path: "/dashboard" },
  // { icon: Cloud, label: "Weather", path: "/dashboard/weather" },
  { icon: Sprout, label: "Analizar hoja", path: "/dashboard/crops" },
  // { icon: Radio, label: "Sensors", path: "/dashboard/sensors" },
  { icon: Radio, label: "Resultados", path: "/dashboard/risks" },
  { icon: Brain, label: "Recomendaciones", path: "/dashboard/ai-predictions" },
  //{ icon: AlertTriangle, label: "Alertas", path: "/dashboard/alerts" },
  { icon: FileText, label: "Reportes", path: "/dashboard/reports" },
  { icon: User, label: "Perfil", path: "/dashboard/profile" },
  { icon: Settings, label: "Configuración", path: "/dashboard/settings" },
];

export default function DashboardLayout() {
  const navigate = useNavigate();
  const location = useLocation();
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const isActive = (path: string) => location.pathname === path;

  return (
    <div className="flex h-screen overflow-hidden bg-background">
      {/* Mobile Overlay */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 bg-black/50 z-40 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Sidebar */}
      <aside
        className={`
          fixed lg:static inset-y-0 left-0 z-50
          w-64 bg-white border-r border-gray-200
          transform transition-transform duration-300 ease-in-out
          ${sidebarOpen ? "translate-x-0" : "-translate-x-full lg:translate-x-0"}
        `}
      >
        <div className="h-full flex flex-col">
          {/* Logo */}
          <div className="p-6 border-b border-gray-200 flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Leaf className="w-8 h-8 text-[#2E7D32]" />
              <div>
                <h1 className="text-xl font-bold text-gray-800">SolenumAI</h1>
                <p className="text-xs text-gray-500">Decisiones Inteligentes</p>
              </div>
            </div>
            <button
              onClick={() => setSidebarOpen(false)}
              className="lg:hidden text-gray-500 hover:text-gray-700"
            >
              <X className="w-6 h-6" />
            </button>
          </div>

          {/* Navigation */}
          <nav className="flex-1 overflow-y-auto p-4">
            <ul className="space-y-1">
              {menuItems.map((item) => {
                const Icon = item.icon;
                const active = isActive(item.path);
                return (
                  <li key={item.path}>
                    <button
                      onClick={() => {
                        navigate(item.path);
                        setSidebarOpen(false);
                      }}
                      className={`
                        w-full flex items-center gap-3 px-4 py-3 rounded-lg
                        transition-colors
                        ${active
                          ? "bg-[#2E7D32] text-white"
                          : "text-gray-700 hover:bg-gray-100"
                        }
                      `}
                    >
                      <Icon className="w-5 h-5" />
                      <span className="font-medium">{item.label}</span>
                    </button>
                  </li>
                );
              })}
            </ul>
          </nav>
        </div>
      </aside>

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Top Bar */}
        <header className="bg-white border-b border-gray-200 px-6 py-4 flex items-center justify-between">
          <button
            onClick={() => setSidebarOpen(true)}
            className="lg:hidden text-gray-700 hover:text-gray-900"
          >
            <Menu className="w-6 h-6" />
          </button>

          <div className="flex-1 lg:flex-none">
            <h2 className="text-xl font-semibold text-gray-800">
              {menuItems.find((item) => isActive(item.path))?.label || "Dashboard"}
            </h2>
          </div>
          <div className="flex items-center gap-4">
            <button
              type="button"
              onClick={() => navigate("/dashboard/profile")}
              aria-label="Abrir perfil de demostración"
              className="flex items-center gap-2 rounded-lg border border-gray-200 bg-white px-3 py-2 text-gray-700 transition-colors hover:bg-gray-50"
            >
              <div className="flex h-9 w-9 items-center justify-center rounded-full bg-[#2E7D32] text-white">
                <User className="h-5 w-5" />
              </div>

              <span className="hidden text-sm font-medium sm:inline">
                Modo demo
              </span>
            </button>
          </div>

        </header>

        {/* Page Content */}
        <main className="flex-1 overflow-auto p-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
