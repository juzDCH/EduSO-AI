"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { api } from "@/lib/api";

type Mision = { id: string; titulo: string; enunciado: string; estado: string; dificultad: string };

export default function Misiones() {
  const [misiones, setMisiones] = useState<Mision[]>([]);
  const [error, setError] = useState("");

  useEffect(() => {
    api<{ misiones: Mision[] }>("/api/v1/missions")
      .then((respuesta) => setMisiones(respuesta.datos.misiones))
      .catch((motivo: Error) => setError(motivo.message));
  }, []);

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-semibold">Centro de misiones</h1>
        <p className="muted mt-2">Cada misión usa un simulador. La recompensa se entrega una sola vez.</p>
      </div>
      {error ? <p className="aviso aviso-error">{error}</p> : null}
      <div className="grid gap-4 md:grid-cols-2">
        {misiones.map((mision) => (
          <article key={mision.id} className="panel">
            <p className="text-xs uppercase tracking-wide text-primary">{mision.estado}</p>
            <h2 className="mt-2 font-medium">{mision.titulo}</h2>
            <p className="muted mt-2">{mision.enunciado}</p>
            <Link href={`/missions/${mision.id}`} className="btn mt-4">
              Abrir
            </Link>
          </article>
        ))}
      </div>
    </div>
  );
}
