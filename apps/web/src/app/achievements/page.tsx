"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";

type Insignia = { id: string; titulo: string };

const TODAS = [
  ["first-mission", "Primera misión"],
  ["system-recovery-specialist", "Especialista en recuperación"],
  ["memory-guardian", "Guardián de memoria"],
  ["process-master", "Maestro de procesos"],
  ["cpu-strategist", "Estratega de CPU"],
  ["terminal-operator", "Operador de terminal"],
];

export default function Logros() {
  const [insignias, setInsignias] = useState<Insignia[]>([]);
  const [error, setError] = useState("");

  useEffect(() => {
    api<{ insignias: Insignia[] }>("/api/v1/achievements")
      .then((respuesta) => setInsignias(respuesta.datos.insignias))
      .catch((motivo: Error) => setError(motivo.message));
  }, []);

  const obtenidas = new Set(insignias.map((insignia) => insignia.id));

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-semibold">Logros</h1>
        <p className="muted mt-2">Se desbloquean cuando una misión entrega su recompensa. Repetir la evaluación no suma otra.</p>
      </div>
      {error ? <p className="aviso aviso-error">{error}</p> : null}
      <div className="grid gap-4 md:grid-cols-2">
        {TODAS.map(([id, titulo]) => (
          <article key={id} className="panel">
            <h2 className="font-medium">{titulo}</h2>
            <p className="muted mt-2">{obtenidas.has(id) ? "Obtenida en esta sesión." : "Todavía no."}</p>
          </article>
        ))}
      </div>
    </div>
  );
}
