"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { api } from "@/lib/api";

type Leccion = {
  id: string;
  titulo: string;
  descripcion: string;
  pregunta_ejemplo: string;
};

type Concepto = { termino: string; definicion: string };

export default function Aprendizaje() {
  const [lecciones, setLecciones] = useState<Leccion[]>([]);
  const [conceptos, setConceptos] = useState<Concepto[]>([]);
  const [error, setError] = useState("");

  useEffect(() => {
    api<{ lecciones: Leccion[] }>("/api/v1/lessons")
      .then((respuesta) => setLecciones(respuesta.datos.lecciones))
      .catch((motivo: Error) => setError(motivo.message));
    api<{ conceptos: Concepto[] }>("/api/v1/concepts")
      .then((respuesta) => setConceptos(respuesta.datos.conceptos))
      .catch((motivo: Error) => setError(motivo.message));
  }, []);

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-semibold">Centro de aprendizaje</h1>
        <p className="muted mt-2">Once lecciones. Cinco salen de la base del tutor y seis amplían el recorrido.</p>
      </div>
      {error ? <p className="aviso aviso-error">{error}</p> : null}
      <div className="grid gap-4 md:grid-cols-2">
        {lecciones.map((leccion) => (
          <article key={leccion.id} className="panel">
            <h2 className="font-medium">{leccion.titulo}</h2>
            <p className="muted mt-2">{leccion.descripcion}</p>
            <Link href={`/learning/${leccion.id}`} className="btn mt-4">
              Leer
            </Link>
          </article>
        ))}
      </div>
      <section className="panel">
        <h2 className="font-medium">Glosario</h2>
        <dl className="mt-3 space-y-2 text-sm">
          {conceptos.map((concepto) => (
            <div key={concepto.termino}>
              <dt className="font-medium">{concepto.termino}</dt>
              <dd className="muted">{concepto.definicion}</dd>
            </div>
          ))}
        </dl>
      </section>
    </div>
  );
}
