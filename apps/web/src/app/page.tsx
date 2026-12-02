"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { api } from "@/lib/api";

type Modulo = {
  clave: string;
  titulo: string;
  responsable: string;
  listo: boolean;
  resumen: string;
};

type Resumen = {
  respondidas?: number;
  total?: number;
  puntaje?: number;
  temas_a_reforzar?: string[];
};

const RUTAS: Record<string, string> = {
  tutor: "/tutor",
  procesos: "/lab/processes",
  memoria: "/lab/memory",
  terminal: "/lab/terminal",
  retos: "/assessments",
};

type Progreso = {
  xp: number;
  nivel: number;
  misiones_completadas: string[];
  temas_a_reforzar: string[];
  recomendacion: { type: string; missionId?: string; concept?: string };
};

export default function Inicio() {
  const [modulos, setModulos] = useState<Modulo[]>([]);
  const [resumen, setResumen] = useState<Resumen | null>(null);
  const [progreso, setProgreso] = useState<Progreso | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api<{ modulos: Modulo[] }>("/api/v1/modules")
      .then((respuesta) => setModulos(respuesta.datos.modulos))
      .catch((motivo: Error) => setError(motivo.message));
    api<{ resumen?: Resumen }>("/api/v1/assessments")
      .then((respuesta) => setResumen(respuesta.datos.resumen ?? null))
      .catch(() => setResumen(null));
    api<Progreso>("/api/v1/learning/progress")
      .then((respuesta) => setProgreso(respuesta.datos))
      .catch(() => setProgreso(null));
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">Laboratorio de Sistemas Operativos</h1>
        <p className="muted mt-2 max-w-2xl">
          Practica procesos, memoria y comandos. El tutor clasifica tu pregunta y responde con el contenido revisado del curso.
        </p>
      </div>
      {error ? <p className="aviso aviso-error">{error}</p> : null}
      <section className="grid gap-4 sm:grid-cols-3">
        <article className="panel">
          <p className="muted">Retos de esta sesión</p>
          <p className="mt-2 text-2xl font-semibold">
            {resumen ? `${resumen.puntaje ?? 0} / ${resumen.respondidas ?? 0}` : "—"}
          </p>
          <p className="muted mt-1">Aciertos sobre respuestas enviadas.</p>
        </article>
        <article className="panel">
          <p className="muted">Preguntas respondidas</p>
          <p className="mt-2 text-2xl font-semibold">
            {resumen ? `${resumen.respondidas ?? 0} / ${resumen.total ?? 0}` : "—"}
          </p>
        </article>
        <article className="panel">
          <p className="muted">Nivel y XP de esta sesión</p>
          <p className="mt-2 text-2xl font-semibold">
            {progreso ? `Nivel ${progreso.nivel} · ${progreso.xp} XP` : "—"}
          </p>
          <p className="muted mt-1">
            {progreso
              ? `${progreso.misiones_completadas.length} misiones con recompensa en esta sesión.`
              : "El progreso aparece cuando la API responde."}
          </p>
        </article>
      </section>
      <section className="panel flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
        <div>
          <p className="text-sm font-medium">Siguiente actividad</p>
          <p className="muted mt-1">
            {progreso?.recomendacion.type === "REINFORCE_CONCEPT"
              ? `Refuerza ${progreso.recomendacion.concept}. Esta recomendación sale de reglas, no del clasificador.`
              : progreso?.recomendacion.type === "REPEAT_MISSION"
                ? `Sigue la misión ${progreso.recomendacion.missionId}.`
                : progreso?.recomendacion.type === "PRACTICE_COMMAND"
                  ? "Practica un comando en la terminal."
                  : `Empieza ${progreso?.recomendacion.missionId ?? "una misión"}.`}
          </p>
          <p className="muted mt-1">
            Refuerzo por retos: {progreso?.temas_a_reforzar.length ? progreso.temas_a_reforzar.join(", ") : "ninguno todavía."}
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <Link href="/tutor" className="btn-ghost">
            Abrir tutor
          </Link>
          <Link href="/lab" className="btn-ghost">
            Abrir laboratorio
          </Link>
          <Link href={progreso?.recomendacion.missionId ? `/missions/${progreso.recomendacion.missionId}` : "/missions"} className="btn">
            Abrir misión
          </Link>
        </div>
      </section>
      <section className="grid gap-4 md:grid-cols-2">
        {modulos.map((modulo) => {
          const ruta = RUTAS[modulo.clave];
          const disponible = modulo.listo && Boolean(ruta);
          return (
            <article key={modulo.clave} className="panel">
              <div className="flex items-start justify-between gap-3">
                <h2 className="font-medium">{modulo.titulo}</h2>
                <span className="rounded-full bg-slate-100 px-2 py-1 text-xs dark:bg-slate-800">
                  {modulo.listo ? "Listo" : "En desarrollo"}
                </span>
              </div>
              <p className="muted mt-2">{modulo.resumen}</p>
              <p className="muted mt-1">{modulo.responsable}</p>
              {disponible ? (
                <Link href={ruta} className="btn mt-4">
                  Abrir
                </Link>
              ) : (
                <p className="muted mt-4">Esta pantalla se habilita cuando el módulo está listo.</p>
              )}
            </article>
          );
        })}
      </section>
    </div>
  );
}
