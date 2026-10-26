
import { useState } from "react";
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

const menuItems = [
  { icon: Home, label: "Principal", path: "/dashboard" },
  { icon: Sprout, label: "Analizar hoja", path: "/dashboard/crops" },
  { icon: Radio, label: "Resultados", path: "/dashboard/risks" },
  {
    icon: Brain,
    label: "Recomendaciones",
    path: "/dashboard/ai-predictions",
  },
  { icon: FileText, label: "Reportes", path: "/dashboard/reports" },
  { icon: User, label: "Perfil", path: "/dashboard/profile" },
  {
    icon: Settings,
    label: "Configuración",
    path: "/dashboard/settings",
  },
];

export default function DashboardLayout() {
  const navigate = useNavigate();
  const location = useLocation();

  const [sidebarOpen, setSidebarOpen] = useState(false);

  const isActive = (path: string) =>
    location.pathname === path;

  const currentPage =
    menuItems.find((item) => isActive(item.path))?.label ??
    "Dashboard";

  function irAPagina(path: string) {
    navigate(path);
    setSidebarOpen(false);
  }

  return (
    <div className="flex h-screen overflow-hidden bg-background">
      {/* Fondo del menú móvil */}
      {sidebarOpen && (
        <button
          type="button"
          aria-label="Cerrar menú lateral"
          onClick={() => setSidebarOpen(false)}
          className="fixed inset-0 z-40 bg-black/50 lg:hidden"
        />
      )}

      {/* Menú lateral */}
      <aside
        id="dashboard-sidebar"
        className={`
          fixed inset-y-0 left-0 z-50
          w-64 border-r border-gray-200 bg-white
          transform transition-transform duration-300 ease-in-out
          lg:static
          ${
            sidebarOpen
              ? "translate-x-0"
              : "-translate-x-full lg:translate-x-0"
          }
        `}
      >
        <div className="flex h-full flex-col">
          {/* Logo */}
          <div className="flex items-center justify-between border-b border-gray-200 p-6">
            <div className="flex items-center gap-2">
              <Leaf className="h-8 w-8 text-[#2E7D32]" />

              <div>
                <h1 className="text-xl font-bold text-gray-800">
                  SolanumIA
                </h1>

                <p className="text-xs text-gray-500">
                  Decisiones Inteligentes
                </p>
              </div>
            </div>

            <button
              type="button"
              onClick={() => setSidebarOpen(false)}
              aria-label="Cerrar menú"
              className="text-gray-500 hover:text-gray-700 lg:hidden"
            >
              <X className="h-6 w-6" />
            </button>
          </div>

          {/* Navegación */}
          <nav
            aria-label="Menú principal"
            className="flex-1 overflow-y-auto p-4"
          >
            <ul className="space-y-1">
              {menuItems.map((item) => {
                const Icon = item.icon;
                const active = isActive(item.path);

                return (
                  <li key={item.path}>
                    <button
                      type="button"
                      aria-current={active ? "page" : undefined}
                      onClick={() => irAPagina(item.path)}
                      className={`
                        flex w-full items-center gap-3
                        rounded-lg px-4 py-3 text-left
                        transition-colors
                        ${
                          active
                            ? "bg-[#2E7D32] text-white"
                            : "text-gray-700 hover:bg-gray-100"
                        }
                      `}
                    >
                      <Icon className="h-5 w-5 shrink-0" />

                      <span className="font-medium">
                        {item.label}
                      </span>
                    </button>
                  </li>
                );
              })}
            </ul>
          </nav>
        </div>
      </aside>

      {/* Contenido principal */}
      <div className="flex min-w-0 flex-1 flex-col">
        {/* Barra superior */}
        <header className="flex items-center justify-between border-b border-gray-200 bg-white px-6 py-4">
          <button
            type="button"
            onClick={() => setSidebarOpen(true)}
            aria-label="Abrir menú"
            aria-expanded={sidebarOpen}
            aria-controls="dashboard-sidebar"
            className="text-gray-700 hover:text-gray-900 lg:hidden"
          >
            <Menu className="h-6 w-6" />
          </button>

          <div className="min-w-0 flex-1 lg:flex-none">
            <h2 className="truncate text-xl font-semibold text-gray-800">
              {currentPage}
            </h2>
          </div>

          {/* Perfil de demostración */}
          <div className="flex items-center gap-4">
            <button
              type="button"
              onClick={() => irAPagina("/dashboard/profile")}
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

        {/* Pantallas */}
        <main className="flex-1 overflow-auto p-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
