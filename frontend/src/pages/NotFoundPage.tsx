import { useEffect } from "react";
import { Link } from "react-router-dom";

export function NotFoundPage() {
  useEffect(() => {
    document.title = "Pagina no encontrada | SolanumIA";
  }, []);

  return (
    <main className="route-state">
      <p className="eyebrow">Error 404</p>
      <h1>Esta pagina no existe.</h1>
      <p>Regresa al inicio para consultar el estado actual de SolanumIA.</p>
      <Link className="button" to="/">Volver al inicio</Link>
    </main>
  );
}
