import { NavLink } from "react-router-dom";
import { Camera, History, Home, User } from "lucide-react";
import type { ReactNode, ButtonHTMLAttributes } from "react";

const navegacion = [
  { to: "/", label: "Inicio", icon: Home },
  { to: "/analizar", label: "Analizar", icon: Camera },
  { to: "/historial", label: "Historial", icon: History },
  { to: "/acceso", label: "Acceso", icon: User },
];

export function Layout({ children }: { children: ReactNode }) {
  return (
    <div className="min-h-screen pb-24 md:pb-0">
      <header className="sticky top-0 z-30 border-b border-border bg-background/90 backdrop-blur">
        <div className="mx-auto flex max-w-5xl items-center justify-between px-4 py-3">
          <NavLink
            to="/"
            className="flex items-center gap-2 font-display text-xl font-bold text-primary"
          >
            <span className="grid h-9 w-9 place-items-center rounded-full bg-tomato text-tomato-foreground">
              S
            </span>
            SolanumIA
          </NavLink>

          <nav
            aria-label="Navegación principal"
            className="hidden gap-1 md:flex"
          >
            {navegacion.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.to === "/"}
                className={({ isActive }) =>
                  `rounded-full px-4 py-2 font-semibold ${
                    isActive
                      ? "bg-secondary text-primary"
                      : "text-muted-foreground hover:bg-secondary"
                  }`
                }
              >
                {item.label}
              </NavLink>
            ))}
          </nav>
        </div>

        <div className="bg-tomato/10 py-1 text-center text-xs font-semibold text-tomato">
          Prototipo de demostración · análisis pendiente de integración
        </div>
      </header>

      <main className="mx-auto max-w-5xl px-4 py-6">{children}</main>

      <nav
        aria-label="Navegación móvil"
        className="fixed inset-x-0 bottom-0 z-30 grid grid-cols-4 border-t border-border bg-card md:hidden"
      >
        {navegacion.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            end={item.to === "/"}
            className={({ isActive }) =>
              `flex flex-col items-center gap-1 py-3 text-xs font-semibold ${
                isActive ? "text-primary" : "text-muted-foreground"
              }`
            }
          >
            <item.icon className="h-6 w-6" aria-hidden="true" />
            {item.label}
          </NavLink>
        ))}
      </nav>
    </div>
  );
}

interface BtnProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: "primary" | "outline" | "danger";
}

export function Btn({
  variant = "primary",
  className = "",
  ...props
}: BtnProps) {
  const variantes = {
    primary: "bg-primary text-primary-foreground hover:opacity-90",
    outline: "border-2 border-primary text-primary hover:bg-secondary",
    danger: "bg-tomato text-tomato-foreground hover:opacity-90",
  };

  return (
    <button
      {...props}
      className={`inline-flex min-h-14 items-center justify-center gap-2 rounded-2xl px-6 text-lg font-bold transition disabled:opacity-50 ${variantes[variant]} ${className}`}
    />
  );
}

export function Aviso({ children }: { children: ReactNode }) {
  return (
    <div className="rounded-2xl border-2 border-warning bg-warning/15 p-4 text-sm font-medium text-foreground">
      {children}
    </div>
  );
}
