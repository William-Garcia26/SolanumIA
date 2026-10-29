import { useEffect } from "react";
import { Link } from "react-router-dom";
import { Camera, Cpu, FileCheck } from "lucide-react";
import { Aviso } from "../components/layout/LovableLayout";
import hero from "../assets/hero.jpg";

const pasos = [
  { icon: Camera, t: "1. Tome una foto", d: "Fotografíe una hoja de tomate con buena luz." },
  { icon: Cpu, t: "2. Análisis con IA", d: "El sistema revisa manchas, colores y daños." },
  { icon: FileCheck, t: "3. Vea el resultado", d: "Categoría probable y qué tan seguro está." },
];

export function HomePage() {
  useEffect(() => { document.title = "SolanumIA · Revisión de hojas de tomate"; }, []);
  return (
    <>
      <section className="overflow-hidden rounded-3xl bg-primary text-primary-foreground shadow-soft md:grid md:grid-cols-2">
        <img src={hero} alt="Hoja de tomate en el campo" className="h-56 w-full object-cover md:h-full" />
        <div className="space-y-4 p-6 md:p-10">
          <p className="text-sm font-bold uppercase tracking-wider opacity-80">Tisma, Masaya · Nicaragua</p>
          <h1 className="font-display text-3xl font-bold leading-tight md:text-5xl">Cuide su tomate con una foto</h1>
          <p className="text-lg opacity-90">SolanumIA le ayuda a detectar de forma preliminar enfermedades, plagas o falta de nutrientes en las hojas.</p>
          <Link to="/analizar" className="inline-flex min-h-14 w-full items-center justify-center gap-2 rounded-2xl bg-tomato px-6 text-lg font-bold text-tomato-foreground md:w-auto">
            <Camera className="h-6 w-6" aria-hidden="true" /> Analizar una hoja
          </Link>
        </div>
      </section>
      <h2 className="mt-10 mb-4 font-display text-2xl font-bold">¿Cómo funciona?</h2>
      <div className="grid gap-4 md:grid-cols-3">
        {pasos.map((p) => (
          <div key={p.t} className="rounded-3xl border border-border bg-card p-5">
            <p.icon className="mb-3 h-9 w-9 text-primary" aria-hidden="true" />
            <h3 className="text-lg font-bold">{p.t}</h3>
            <p className="text-muted-foreground">{p.d}</p>
          </div>
        ))}
      </div>
      <div className="mt-8"><Aviso>SolanumIA no reemplaza a un técnico agrícola. Los resultados son orientativos y no son un diagnóstico definitivo.</Aviso></div>
    </>
  );
}
