import { useEffect } from "react";

import { SiteHeader } from "../components/layout/SiteHeader";

export function HomePage() {
  useEffect(() => {
    document.title = "SolanumIA | Observacion preliminar de tomate";
  }, []);

  return (
    <div className="app-shell">
      <SiteHeader />
      <main>
        <section className="hero" aria-labelledby="hero-title">
          <div className="hero-copy">
            <p className="eyebrow">Tisma, Masaya · observacion responsable</p>
            <h1 id="hero-title">Una lectura inicial para cuidar cada hoja de tomate.</h1>
            <p className="hero-lede">
              SolanumIA prepara un apoyo visual para identificar señales en hojas de tomate.
              Sus resultados futuros seran preliminares y nunca sustituiran la orientacion agronomica.
            </p>
            <a className="button" href="#alcance">Ver el alcance actual</a>
          </div>
          <aside className="field-note" aria-label="Estado actual del sistema">
            <p className="field-note__label">Cuaderno de campo · fase inicial</p>
            <div className="leaf-grid" aria-hidden="true">
              <span /><span /><span /><span /><span /><span />
            </div>
            <p>La aplicacion esta preparando sus bases tecnicas. Aun no analiza imagenes ni entrega diagnosticos.</p>
          </aside>
        </section>

        <section className="principles" aria-label="Principios de SolanumIA">
          <article>
            <span className="principle-index">01</span>
            <h2>Datos con procedencia</h2>
            <p>Las etiquetas y la fuente de cada imagen se conservaran antes de entrenar cualquier modelo.</p>
          </article>
          <article>
            <span className="principle-index">02</span>
            <h2>Resultados con limites</h2>
            <p>La confianza, las limitaciones y la necesidad de validacion seran parte de cada resultado futuro.</p>
          </article>
          <article>
            <span className="principle-index">03</span>
            <h2>Tecnologia mantenible</h2>
            <p>La interfaz, la API y el entrenamiento evolucionan por separado para poder verificarse mejor.</p>
          </article>
        </section>

        <section id="alcance" className="scope" aria-labelledby="scope-title">
          <p className="eyebrow">Alcance actual</p>
          <h2 id="scope-title">Base de software, no sistema diagnostico.</h2>
          <p>Esta etapa prepara la arquitectura, las pruebas y la trazabilidad de datos. La inspeccion de PlantVillage y Tomato-Village, la taxonomia y el entrenamiento siguen pendientes de autorizacion academica.</p>
        </section>
      </main>
      <footer className="site-footer">SolanumIA · investigacion universitaria · deteccion preliminar</footer>
    </div>
  );
}
