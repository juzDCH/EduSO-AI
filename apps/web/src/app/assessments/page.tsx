"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";

type Pregunta = { id: string; tema: string; enunciado: string; opciones: string[] };
type Actual = {
  finalizado?: boolean;
  numero?: number;
  total?: number;
  pregunta?: Pregunta;
  respondidas?: number;
  puntaje?: number;
  temas_a_reforzar?: string[];
};
type Retro = Actual & { acierto?: boolean; explicacion?: string; opcion_correcta?: number };

export default function Retos() {
  const [actual, setActual] = useState<Actual | null>(null);
  const [retro, setRetro] = useState<Retro | null>(null);
  const [error, setError] = useState("");

  async function cargar() {
    const respuesta = await api<Actual>("/api/v1/assessments");
    setActual(respuesta.datos);
  }

  useEffect(() => {
    cargar().catch((motivo: Error) => setError(motivo.message));
  }, []);

  async function responder(opcion: number) {
    if (!actual?.pregunta) {
      return;
    }
    setError("");
    try {
      const respuesta = await api<Retro>("/api/v1/assessments/answer", {
        method: "POST",
        body: JSON.stringify({ preguntaId: actual.pregunta.id, opcion }),
      });
      setRetro(respuesta.datos);
      await cargar();
    } catch (motivo) {
      setError(motivo instanceof Error ? motivo.message : "No se pudo evaluar la respuesta.");
    }
  }

  async function reiniciar() {
    await api("/api/v1/assessments/reset", { method: "POST" });
    setRetro(null);
    await cargar();
  }

  const terminado = actual?.finalizado === true || !actual?.pregunta;

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="text-2xl font-semibold">Retos</h1>
          <p className="muted mt-2">Diez preguntas, dos por tema. El puntaje sale de las respuestas de esta sesión.</p>
        </div>
        <button type="button" className="btn-ghost" onClick={() => reiniciar().catch((motivo: Error) => setError(motivo.message))}>
          Reiniciar
        </button>
      </div>
      {error ? <p className="aviso aviso-error">{error}</p> : null}
      {retro ? (
        <p className={`aviso ${retro.acierto ? "aviso-ok" : "aviso-error"}`}>
          {retro.acierto ? "Correcto." : "Incorrecto."} {retro.explicacion} Puntaje: {retro.puntaje} de {retro.respondidas}.
        </p>
      ) : null}
      {actual && !terminado && actual.pregunta ? (
        <section className="panel space-y-3">
          <p className="muted">
            Pregunta {actual.numero} de {actual.total} · {actual.pregunta.tema}
          </p>
          <h2 className="text-lg font-medium">{actual.pregunta.enunciado}</h2>
          <div className="grid gap-2">
            {actual.pregunta.opciones.map((opcion, indice) => (
              <button key={opcion} type="button" className="btn-ghost justify-start text-left" onClick={() => responder(indice)}>
                {opcion}
              </button>
            ))}
          </div>
        </section>
      ) : null}
      {actual && terminado ? (
        <section className="panel">
          <h2 className="font-medium">Sesión completa</h2>
          <p className="mt-2">
            {actual.puntaje ?? retro?.puntaje ?? 0} aciertos de {actual.respondidas ?? actual.total ?? 0} respuestas.
          </p>
          <p className="muted mt-2">
            Refuerzo: {(actual.temas_a_reforzar ?? []).length > 0 ? actual.temas_a_reforzar?.join(", ") : "ningún tema."}
          </p>
        </section>
      ) : null}
    </div>
  );
}
