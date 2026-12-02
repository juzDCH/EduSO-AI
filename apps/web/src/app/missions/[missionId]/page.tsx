"use client";

import Link from "next/link";
import { FormEvent, useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { api } from "@/lib/api";

type Bloque = { id: number; proceso_id: number; megabytes: number };
type Proceso = { id: number; nombre: string; estado: string };
type Mision = {
  id: string;
  titulo: string;
  enunciado: string;
  estado: string;
  tipo?: string;
  nota?: string;
  errores: number;
  pistas_usadas: number;
  pistas_disponibles: number;
  laboratorio?: { bloques?: Bloque[]; libre_mb?: number; total_mb?: number; procesos?: Proceso[] };
  estados?: string[];
  trabajos?: { id: string; llegada: number; rafaga: number }[];
  ultimo?: { algoritmo: string; quantum: number; plan: { espera_promedio: number } } | null;
  ruta_actual?: string;
  salida?: string;
  informe?: string;
};

export default function MisionDinamica() {
  const params = useParams<{ missionId: string }>();
  const [mision, setMision] = useState<Mision | null>(null);
  const [aviso, setAviso] = useState<{ ok: boolean; texto: string } | null>(null);
  const [error, setError] = useState("");
  const [justificacion, setJustificacion] = useState("");
  const [linea, setLinea] = useState("");
  const [algoritmo, setAlgoritmo] = useState("RR");
  const [quantum, setQuantum] = useState("2");

  const ruta = `/api/v1/missions/${params.missionId}`;

  async function cargar() {
    const respuesta = await api<Mision>(ruta);
    setMision(respuesta.datos);
  }

  useEffect(() => {
    cargar().catch((motivo: Error) => setError(motivo.message));
  }, [params.missionId]);

  async function actuar(camino: string, cuerpo?: unknown) {
    setError("");
    const respuesta = await api<Mision>(camino, {
      method: "POST",
      body: cuerpo ? JSON.stringify(cuerpo) : undefined,
    });
    setAviso({ ok: respuesta.ok, texto: respuesta.mensaje });
    setMision(respuesta.datos);
  }

  function enviarAccion(accion: string, payload: Record<string, unknown>) {
    actuar(`${ruta}/act`, { accion, payload }).catch((motivo: Error) => setError(motivo.message));
  }

  if (error && !mision) {
    return <p className="aviso aviso-error">{error}</p>;
  }
  if (!mision) {
    return <p className="muted">Cargando la misión…</p>;
  }

  return (
    <div className="space-y-5">
      <Link href="/missions" className="muted hover:underline">
        Volver a las misiones
      </Link>
      <div>
        <h1 className="text-2xl font-semibold">{mision.titulo}</h1>
        <p className="muted mt-2">{mision.enunciado}</p>
      </div>
      {error ? <p className="aviso aviso-error">{error}</p> : null}
      {aviso ? <p className={`aviso ${aviso.ok ? "aviso-ok" : "aviso-error"}`}>{aviso.texto}</p> : null}
      {mision.nota ? <p className="muted">{mision.nota}</p> : null}
      <p className="text-sm">
        Estado {mision.estado} · errores {mision.errores}
      </p>
      <div className="flex flex-wrap gap-2">
        <button type="button" className="btn" onClick={() => actuar(`${ruta}/start`).catch((motivo: Error) => setError(motivo.message))}>
          {mision.estado === "AVAILABLE" ? "Empezar" : "Reiniciar escenario"}
        </button>
        <button
          type="button"
          className="btn-ghost"
          disabled={mision.estado !== "IN_PROGRESS"}
          onClick={() => actuar(`${ruta}/hint`).catch((motivo: Error) => setError(motivo.message))}
        >
          Pista {mision.pistas_usadas}/{mision.pistas_disponibles}
        </button>
      </div>
      {mision.tipo === "memoria" ? (
        <section className="space-y-3">
          <p>
            Libre {mision.laboratorio?.libre_mb} / {mision.laboratorio?.total_mb} MB
          </p>
          {(mision.laboratorio?.bloques ?? []).map((bloque) => (
            <article key={bloque.id} className="panel flex items-center justify-between gap-3">
              <p>
                Bloque {bloque.id} · proceso {bloque.proceso_id} · {bloque.megabytes} MB
              </p>
              <button type="button" className="btn" disabled={mision.estado !== "IN_PROGRESS"} onClick={() => enviarAccion("liberar", { bloqueId: bloque.id })}>
                Liberar
              </button>
            </article>
          ))}
        </section>
      ) : null}
      {mision.tipo === "procesos" ? (
        <section className="space-y-3">
          {(mision.laboratorio?.procesos ?? []).map((proceso) => (
            <article key={proceso.id} className="panel space-y-2">
              <p>
                PID {proceso.id} · {proceso.nombre} · {proceso.estado}
              </p>
              <div className="flex flex-wrap gap-2">
                {(mision.estados ?? []).map((estado) => (
                  <button
                    key={estado}
                    type="button"
                    className="btn-ghost"
                    disabled={mision.estado !== "IN_PROGRESS"}
                    onClick={() => enviarAccion("transicionar", { procesoId: proceso.id, destino: estado })}
                  >
                    {estado}
                  </button>
                ))}
              </div>
            </article>
          ))}
        </section>
      ) : null}
      {mision.tipo === "planificacion" ? (
        <form
          className="panel flex flex-wrap items-end gap-3"
          onSubmit={(evento: FormEvent) => {
            evento.preventDefault();
            enviarAccion("elegir", { algoritmo, quantum: Number(quantum) });
          }}
        >
          <p className="w-full text-sm">
            {(mision.trabajos ?? []).map((trabajo) => `${trabajo.id} llega ${trabajo.llegada} ráfaga ${trabajo.rafaga}`).join(" · ")}
          </p>
          <label className="text-sm" htmlFor="algoritmo">
            Algoritmo
            <select id="algoritmo" className="field mt-1" value={algoritmo} onChange={(evento) => setAlgoritmo(evento.target.value)}>
              {["FCFS", "SJF", "RR", "PRIORIDAD"].map((opcion) => (
                <option key={opcion}>{opcion}</option>
              ))}
            </select>
          </label>
          <label className="text-sm" htmlFor="quantum-mision">
            Quantum
            <input id="quantum-mision" className="field mt-1" value={quantum} onChange={(evento) => setQuantum(evento.target.value)} />
          </label>
          <button className="btn" type="submit" disabled={mision.estado !== "IN_PROGRESS"}>
            Probar
          </button>
          {mision.ultimo ? (
            <p className="w-full text-sm">
              Último: {mision.ultimo.algoritmo}, quantum {mision.ultimo.quantum}, espera promedio {mision.ultimo.plan.espera_promedio}
            </p>
          ) : null}
        </form>
      ) : null}
      {mision.tipo === "terminal" ? (
        <form
          className="panel space-y-3"
          onSubmit={(evento: FormEvent) => {
            evento.preventDefault();
            enviarAccion("comando", { linea });
            setLinea("");
          }}
        >
          <p className="font-mono text-sm">{mision.ruta_actual}</p>
          {mision.salida ? <pre className="whitespace-pre-wrap text-sm">{mision.salida}</pre> : null}
          <input className="field font-mono" value={linea} onChange={(evento) => setLinea(evento.target.value)} aria-label="Comando de la misión" />
          <button className="btn" type="submit" disabled={mision.estado !== "IN_PROGRESS"}>
            Ejecutar
          </button>
        </form>
      ) : null}
      <form
        className="panel space-y-3"
        onSubmit={(evento) => {
          evento.preventDefault();
          actuar(`${ruta}/evaluate`, { justificacion }).catch((motivo: Error) => setError(motivo.message));
        }}
      >
        <label htmlFor="justificacion" className="text-sm font-medium">
          Justifica tu decisión
        </label>
        <textarea id="justificacion" className="field min-h-24" value={justificacion} onChange={(evento) => setJustificacion(evento.target.value)} />
        <button className="btn" type="submit" disabled={mision.estado === "AVAILABLE"}>
          Evaluar
        </button>
        {mision.informe ? <p>{mision.informe}</p> : null}
      </form>
    </div>
  );
}
