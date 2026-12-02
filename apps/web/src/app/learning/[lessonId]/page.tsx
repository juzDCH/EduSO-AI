"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import { api } from "@/lib/api";

type Leccion = {
  id: string;
  titulo: string;
  descripcion: string;
  explicacion: string;
  analogia: string;
  ejemplo: string;
  pregunta_comprobacion: string;
  pregunta_ejemplo: string;
  objetivo?: string;
  visualizacion?: string;
  actividad?: string;
  retroalimentacion?: string;
};

export default function Leccion() {
  const params = useParams<{ lessonId: string }>();
  const [leccion, setLeccion] = useState<Leccion | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api<Leccion>(`/api/v1/lessons/${params.lessonId}`)
      .then((respuesta) => setLeccion(respuesta.datos))
      .catch((motivo: Error) => setError(motivo.message));
  }, [params.lessonId]);

  if (error) {
    return <p className="aviso aviso-error">{error}</p>;
  }
  if (!leccion) {
    return <p className="muted">Cargando la lección…</p>;
  }

  return (
    <article className="space-y-4">
      <Link href="/learning" className="muted hover:underline">
        Volver al centro
      </Link>
      <h1 className="text-2xl font-semibold">{leccion.titulo}</h1>
      <p className="muted">{leccion.descripcion}</p>
      <section className="panel space-y-3">
        <h2 className="font-medium">Explicación</h2>
        <p>{leccion.explicacion}</p>
        <h2 className="font-medium">Analogía</h2>
        <p>{leccion.analogia}</p>
        <h2 className="font-medium">Ejemplo</h2>
        <p>{leccion.ejemplo}</p>
        <h2 className="font-medium">Pregunta de comprobación</h2>
        <p>{leccion.pregunta_comprobacion}</p>
        {leccion.objetivo ? (
          <>
            <h2 className="font-medium">Objetivo</h2>
            <p>{leccion.objetivo}</p>
          </>
        ) : null}
        {leccion.visualizacion ? (
          <>
            <h2 className="font-medium">Visualización</h2>
            <p>{leccion.visualizacion}</p>
          </>
        ) : null}
        {leccion.actividad ? (
          <>
            <h2 className="font-medium">Actividad</h2>
            <p>{leccion.actividad}</p>
          </>
        ) : null}
        {leccion.retroalimentacion ? (
          <>
            <h2 className="font-medium">Retroalimentación</h2>
            <p>{leccion.retroalimentacion}</p>
          </>
        ) : null}
      </section>
      <Link href={`/tutor?q=${encodeURIComponent(leccion.pregunta_ejemplo)}`} className="btn">
        Preguntarle al tutor
      </Link>
    </article>
  );
}
