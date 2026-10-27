import { useEffect, useRef, useState } from "react";
import { Outlet, useNavigate, useLocation } from "react-router-dom";
import * as Dialog from "@radix-ui/react-dialog";
import {
  Home, Sprout, Radio, Brain, FileText, User, Settings, Menu, X, Leaf,
} from "lucide-react";

const menuItems = [
  { icon: Home, label: "Principal", path: "/dashboard" },
  { icon: Sprout, label: "Analizar hoja", path: "/dashboard/crops" },
  { icon: Radio, label: "Resultados", path: "/dashboard/risks" },
  { icon: Brain, label: "Recomendaciones", path: "/dashboard/ai-predictions" },
  { icon: FileText, label: "Reportes", path: "/dashboard/reports" },
  { icon: User, label: "Perfil", path: "/dashboard/profile" },
  { icon: Settings, label: "Configuración", path: "/dashboard/settings" },
];

function Navigation({ path, onNavigate }: {
  path: string;
  onNavigate: (path: string) => void;
}) {
  return (
    <nav aria-label="Menú principal" className="min-h-0 flex-1 overflow-y-auto p-4">
      <ul className="space-y-1">
        {menuItems.map((item) => {
          const Icon = item.icon;
          const active = path === item.path;
          return (
            <li key={item.path}>
              <button
                type="button"
                aria-current={active ? "page" : undefined}
                onClick={() => onNavigate(item.path)}
                className={`flex min-h-11 w-full items-center gap-3 rounded-lg px-4 py-3 text-left transition-colors ${
                  active ? "bg-[#2E7D32] text-white" : "text-gray-700 hover:bg-gray-100"
                }`}
              >
                <Icon aria-hidden="true" className="h-5 w-5 shrink-0" />
                <span className="font-medium">{item.label}</span>
              </button>
            </li>
          );
        })}
      </ul>
    </nav>
  );
}

export default function DashboardLayout() {
  const navigate = useNavigate();
  const location = useLocation();
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const mainRef = useRef<HTMLElement>(null);
  const navigationRef = useRef(false);
  const currentPage = menuItems.find((item) => item.path === location.pathname)?.label ?? "Dashboard";

  useEffect(() => {
    const main = mainRef.current;
    if (main) {
      main.scrollTop = 0;
      main.focus();
    }
  }, [location.pathname]);

  useEffect(() => {
    if (!window.matchMedia) return;
    const desktop = window.matchMedia("(min-width: 1024px)");
    const closeOnDesktop = () => {
      if (desktop.matches) setSidebarOpen(false);
    };
    desktop.addEventListener("change", closeOnDesktop);
    return () => desktop.removeEventListener("change", closeOnDesktop);
  }, []);

  function irAPagina(path: string) {
    navigationRef.current = sidebarOpen;
    navigate(path);
    setSidebarOpen(false);
  }

  return (
    <Dialog.Root open={sidebarOpen} onOpenChange={setSidebarOpen}>
      <div className="dashboard-shell flex h-dvh overflow-hidden bg-background">
        <a
          href="#dashboard-content"
          className="sr-only z-[60] rounded-lg bg-white p-3 text-[#2E7D32] focus:not-sr-only focus:fixed focus:left-4 focus:top-4"
        >
          Ir al contenido principal
        </a>

        <aside className="hidden w-64 shrink-0 flex-col border-r border-gray-200 bg-white lg:flex">
          <div className="flex items-center gap-2 border-b border-gray-200 p-6">
            <Leaf aria-hidden="true" className="h-8 w-8 shrink-0 text-[#2E7D32]" />
            <div>
              <p className="text-xl font-bold text-gray-800">SolanumIA</p>
              <p className="text-xs text-gray-600">Decisiones Inteligentes</p>
            </div>
          </div>
          <Navigation path={location.pathname} onNavigate={irAPagina} />
        </aside>

        <div className="flex min-w-0 flex-1 flex-col">
          <header className="flex shrink-0 items-center gap-3 border-b border-gray-200 bg-white px-4 py-3 sm:px-6">
            <Dialog.Trigger asChild>
              <button
                type="button"
                aria-label="Abrir menú"
                className="flex h-11 w-11 shrink-0 items-center justify-center rounded-lg text-gray-700 hover:bg-gray-100 lg:hidden"
              >
                <Menu aria-hidden="true" className="h-6 w-6" />
              </button>
            </Dialog.Trigger>
            <p className="min-w-0 flex-1 truncate text-lg font-semibold text-gray-800 sm:text-xl">
              {currentPage}
            </p>
            <button
              type="button"
              onClick={() => irAPagina("/dashboard/profile")}
              aria-label="Abrir perfil de demostración"
              className="flex min-h-11 shrink-0 items-center gap-2 rounded-lg border border-gray-200 bg-white p-2 text-gray-700 hover:bg-gray-50 sm:px-3"
            >
              <span className="flex h-9 w-9 items-center justify-center rounded-full bg-[#2E7D32] text-white">
                <User aria-hidden="true" className="h-5 w-5" />
              </span>
              <span className="hidden text-sm font-medium sm:inline">Modo demo</span>
            </button>
          </header>
          <main
            id="dashboard-content"
            ref={mainRef}
            tabIndex={-1}
            aria-label={currentPage}
            className="min-h-0 flex-1 overflow-auto p-4 sm:p-6"
          >
            <Outlet />
          </main>
        </div>
      </div>

      <Dialog.Portal>
        <Dialog.Overlay className="fixed inset-0 z-40 bg-black/50 lg:hidden" />
        <Dialog.Content
          className="fixed inset-y-0 left-0 z-50 flex w-72 max-w-[calc(100%_-_2rem)] flex-col bg-white shadow-xl lg:hidden"
          onCloseAutoFocus={(event) => {
            if (navigationRef.current) {
              event.preventDefault();
              navigationRef.current = false;
              mainRef.current?.focus();
            }
          }}
        >
          <div className="flex items-center justify-between gap-2 border-b border-gray-200 p-4">
            <div>
              <Dialog.Title className="font-semibold text-gray-800">Menú principal</Dialog.Title>
              <Dialog.Description className="text-sm text-gray-600">Secciones de SolanumIA</Dialog.Description>
            </div>
            <Dialog.Close asChild>
              <button type="button" aria-label="Cerrar menú" className="flex h-11 w-11 shrink-0 items-center justify-center rounded-lg hover:bg-gray-100">
                <X aria-hidden="true" className="h-6 w-6" />
              </button>
            </Dialog.Close>
          </div>
          <Navigation path={location.pathname} onNavigate={irAPagina} />
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
}
