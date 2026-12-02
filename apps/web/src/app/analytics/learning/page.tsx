"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";

type Progreso = {
  xp: number;
  nivel: number;
  misiones_completadas: string[];
  temas_a_reforzar: string[];
  nota_analitica?: string;
  actividad: { tipo: string; detalle: string }[];
  retos: { respondidas?: number; total?: number; puntaje?: number; finalizado?: boolean };
};

export default function Analitica() {
  const [progreso, setProgreso] = useState<Progreso | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api<Progreso>("/api/v1/learning/progress")
      .then((respuesta) => setProgreso(respuesta.datos))
      .catch((motivo: Error) => setError(motivo.message));
  }, []);

  if (error) {
    return <p className="aviso aviso-error">{error}</p>;
  }
  if (!progreso) {
    return <p className="muted">Cargando la actividad de esta sesión…</p>;
  }

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-semibold">Analítica de aprendizaje</h1>
        <p className="muted mt-2">{progreso.nota_analitica}</p>
      </div>
      <section className="grid gap-4 sm:grid-cols-3">
        <article className="panel">
          <p className="muted">Actividad registrada</p>
          <p className="mt-2 text-2xl font-semibold">{progreso.actividad.length}</p>
        </article>
        <article className="panel">
          <p className="muted">Retos medidos</p>
          <p className="mt-2 text-2xl font-semibold">
            {progreso.retos.puntaje ?? 0}/{progreso.retos.respondidas ?? 0}
          </p>
        </article>
        <article className="panel">
          <p className="muted">Misiones con recompensa</p>
          <p className="mt-2 text-2xl font-semibold">{progreso.misiones_completadas.length}</p>
        </article>
      </section>
      <section className="panel">
        <h2 className="font-medium">Refuerzo sugerido por reglas</h2>
        <p className="muted mt-2">
          {progreso.temas_a_reforzar.length ? progreso.temas_a_reforzar.join(", ") : "Todavía no hay temas fallados en los retos."}
        </p>
        <p className="mt-2 text-sm">Nivel {progreso.nivel} · {progreso.xp} XP de esta sesión.</p>
      </section>
      <section className="panel">
        <h2 className="font-medium">Eventos de la sesión</h2>
        <ul className="mt-3 space-y-2 text-sm">
          {progreso.actividad.length === 0 ? <li className="muted">Aún no hay eventos.</li> : null}
          {progreso.actividad.map((evento, indice) => (
            <li key={`${evento.tipo}-${indice}`}>
              {evento.tipo}: {evento.detalle}
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}
