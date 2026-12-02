"use client";

import { FormEvent, useEffect, useState } from "react";
import Link from "next/link";
import { api } from "@/lib/api";

type AccionVisual = { type: string; targetId: string; href?: string; origen: string };
type Respuesta = {
  titulo: string;
  explicacion: string;
  analogia: string;
  ejemplo: string;
  pregunta_comprobacion: string;
  intencion: string | null;
  intencion_sugerida: string | null;
  confianza: number;
  requiere_reformular: boolean;
  texto_normalizado: string;
  acciones_visuales?: AccionVisual[];
};

export default function Tutor() {
  const [pregunta, setPregunta] = useState("");
  const [respuesta, setRespuesta] = useState<Respuesta | null>(null);
  const [error, setError] = useState("");
  const [enviando, setEnviando] = useState(false);

  useEffect(() => {
    const consulta = new URLSearchParams(window.location.search).get("q");
    if (consulta) {
      setPregunta(consulta);
    }
  }, []);

  async function enviar(evento: FormEvent) {
    evento.preventDefault();
    setError("");
    setRespuesta(null);
    setEnviando(true);
    try {
      const resultado = await api<Respuesta>("/api/v1/tutor/query", {
        method: "POST",
        body: JSON.stringify({ pregunta }),
      });
      setRespuesta(resultado.datos);
    } catch (motivo) {
      setError(motivo instanceof Error ? motivo.message : "No se pudo consultar al tutor.");
    } finally {
      setEnviando(false);
    }
  }

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-semibold">Tutor IA</h1>
        <p className="muted mt-2">
          El modelo reconoce el tema. La explicación sale de la base de conocimiento, no de un generador de texto.
        </p>
      </div>
      <form onSubmit={enviar} className="panel space-y-3">
        <label htmlFor="pregunta" className="text-sm font-medium">
          Pregunta
        </label>
        <textarea
          id="pregunta"
          className="field min-h-24"
          value={pregunta}
          maxLength={500}
          onChange={(evento) => setPregunta(evento.target.value)}
        />
        <button className="btn" type="submit" disabled={enviando}>
          {enviando ? "Consultando…" : "Preguntar"}
        </button>
      </form>
      {error ? <p className="aviso aviso-error">{error}</p> : null}
      {respuesta ? (
        <article className="panel space-y-3">
          <h2 className="text-lg font-medium">{respuesta.titulo}</h2>
          <p>{respuesta.explicacion}</p>
          {respuesta.analogia ? (
            <>
              <h3 className="font-medium">Analogía</h3>
              <p>{respuesta.analogia}</p>
            </>
          ) : null}
          {respuesta.ejemplo ? (
            <>
              <h3 className="font-medium">Ejemplo</h3>
              <p>{respuesta.ejemplo}</p>
            </>
          ) : null}
          {respuesta.pregunta_comprobacion ? (
            <>
              <h3 className="font-medium">Comprueba</h3>
              <p>{respuesta.pregunta_comprobacion}</p>
            </>
          ) : null}
          <p className="muted">
            Intención: {respuesta.intencion ?? respuesta.intencion_sugerida ?? "sin clasificar"}. Puntuación del
            clasificador: {Math.round(respuesta.confianza * 100)} %. No mide lo que el estudiante ha aprendido.
          </p>
          {(respuesta.acciones_visuales ?? []).length > 0 ? (
            <div>
              <h3 className="font-medium">Vistas relacionadas</h3>
              <p className="muted mt-1">El modelo solo eligió el tema. Estos enlaces salen de una regla fija y no cambian el simulador.</p>
              <div className="mt-2 flex flex-wrap gap-2">
                {respuesta.acciones_visuales?.map((accion) =>
                  accion.href ? (
                    <Link key={`${accion.type}-${accion.targetId}`} className="btn-ghost" href={accion.href}>
                      {accion.type} · {accion.targetId}
                    </Link>
                  ) : null,
                )}
              </div>
            </div>
          ) : null}
          <details>
            <summary className="cursor-pointer text-sm">Texto normalizado</summary>
            <p className="muted mt-2">{respuesta.texto_normalizado || "—"}</p>
          </details>
        </article>
      ) : null}
    </div>
  );
}
