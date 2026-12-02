"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { api } from "@/lib/api";

type Procesos = { procesos: { id: number; estado: string; cpu: number }[]; nota?: string };
type Memoria = { total_mb: number; usado_mb: number; libre_mb: number };

export default function Laboratorio() {
  const [procesos, setProcesos] = useState<Procesos | null>(null);
  const [memoria, setMemoria] = useState<Memoria | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api<Procesos>("/api/v1/lab/processes")
      .then((respuesta) => setProcesos(respuesta.datos))
      .catch((motivo: Error) => setError(motivo.message));
    api<Memoria>("/api/v1/lab/memory")
      .then((respuesta) => setMemoria(respuesta.datos))
      .catch((motivo: Error) => setError(motivo.message));
  }, []);

  const ejecutando = procesos?.procesos.filter((proceso) => proceso.estado === "Ejecutando").length ?? 0;
  const cpu = procesos?.procesos.reduce((suma, proceso) => suma + (proceso.estado === "Terminado" ? 0 : proceso.cpu), 0) ?? 0;

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-semibold">Laboratorio</h1>
        <p className="muted mt-2">
          Procesos, memoria y terminal comparten la sesión. Cada cifra sale del simulador, no de este computador.
        </p>
      </div>
      {error ? <p className="aviso aviso-error">{error}</p> : null}
      <section className="grid gap-4 sm:grid-cols-3">
        <article className="panel">
          <p className="muted">Procesos</p>
          <p className="mt-2 text-2xl font-semibold">{procesos ? procesos.procesos.length : "—"}</p>
          <p className="muted mt-1">{ejecutando} en ejecución.</p>
        </article>
        <article className="panel">
          <p className="muted">CPU didáctica declarada</p>
          <p className="mt-2 text-2xl font-semibold">{procesos ? `${cpu} %` : "—"}</p>
        </article>
        <article className="panel">
          <p className="muted">RAM ficticia</p>
          <p className="mt-2 text-2xl font-semibold">{memoria ? `${memoria.usado_mb} / ${memoria.total_mb} MB` : "—"}</p>
          <p className="muted mt-1">{memoria ? `${memoria.libre_mb} MB libres.` : ""}</p>
        </article>
      </section>
      {procesos?.nota ? <p className="muted">{procesos.nota}</p> : null}
      <section className="grid gap-3 sm:grid-cols-2">
        <Link className="panel font-medium" href="/lab/architecture">
          Arquitectura
        </Link>
        <Link className="panel font-medium" href="/lab/processes">
          Procesos
        </Link>
        <Link className="panel font-medium" href="/lab/cpu">
          Planificación
        </Link>
        <Link className="panel font-medium" href="/lab/memory">
          Memoria
        </Link>
        <Link className="panel font-medium" href="/lab/terminal">
          Terminal
        </Link>
        <Link className="panel font-medium" href="/tutor">
          Tutor
        </Link>
        <Link className="panel font-medium" href="/missions/system-recovery">
          Misión de recuperación
        </Link>
      </section>
    </div>
  );
}
