"use client";

import { FormEvent, useEffect, useState } from "react";
import dynamic from "next/dynamic";
import { api, type Sobre } from "@/lib/api";

const VisorPieza = dynamic(() => import("@/components/pieza-3d").then((mod) => mod.VisorPieza), {
  ssr: false,
  loading: () => <p className="text-sm text-slate-400">Cargando el modelo local…</p>,
});

type Proceso = {
  id: number;
  nombre: string;
  estado: string;
  cpu: number;
  memoria_mb: number;
  prioridad: number;
  tipo: string;
  esencial: boolean;
  turnos: number;
};
type Evento = { proceso_id: number; desde: string; hacia: string; explicacion: string };
type Estado = { procesos: Proceso[]; historial: Evento[]; estados: string[]; nota?: string };

export default function Procesos() {
  const [estado, setEstado] = useState<Estado | null>(null);
  const [nombre, setNombre] = useState("");
  const [cpu, setCpu] = useState("0");
  const [memoria, setMemoria] = useState("0");
  const [prioridadNueva, setPrioridadNueva] = useState("0");
  const [esencial, setEsencial] = useState(false);
  const [destinos, setDestinos] = useState<Record<number, string>>({});
  const [prioridades, setPrioridades] = useState<Record<number, string>>({});
  const [aviso, setAviso] = useState<{ ok: boolean; texto: string } | null>(null);
  const [error, setError] = useState("");

  async function cargar() {
    const respuesta = await api<Estado>("/api/v1/lab/processes");
    setEstado(respuesta.datos);
  }

  useEffect(() => {
    cargar().catch((motivo: Error) => setError(motivo.message));
  }, []);

  function mostrar(respuesta: Sobre<unknown>) {
    setAviso({ ok: respuesta.ok, texto: respuesta.mensaje });
  }

  async function crear(evento: FormEvent) {
    evento.preventDefault();
    setError("");
    try {
      const respuesta = await api("/api/v1/lab/processes", {
        method: "POST",
        body: JSON.stringify({
          nombre,
          cpu: Number(cpu),
          memoria_mb: Number(memoria),
          prioridad: Number(prioridadNueva),
          esencial,
        }),
      });
      mostrar(respuesta);
      setNombre("");
      await cargar();
    } catch (motivo) {
      setError(motivo instanceof Error ? motivo.message : "No se pudo crear el proceso.");
    }
  }

  async function operar(ruta: string, cuerpo: Record<string, string | number | boolean>) {
    setError("");
    try {
      const respuesta = await api(ruta, {
        method: "POST",
        body: JSON.stringify(cuerpo),
      });
      mostrar(respuesta);
      await cargar();
    } catch (motivo) {
      setError(motivo instanceof Error ? motivo.message : "No se pudo actualizar el proceso.");
    }
  }

  async function reiniciar() {
    await api("/api/v1/lab/processes/reset", { method: "POST" });
    setAviso({ ok: true, texto: "El simulador de procesos volvió a empezar." });
    await cargar();
  }

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="text-2xl font-semibold">Procesos</h1>
          <p className="muted mt-2">
            Estados: Nuevo, Listo, Ejecutando, Esperando y Terminado. CPU, memoria y prioridad son cifras didácticas.
          </p>
          <div className="mt-3 flex flex-wrap gap-2">
            {["Nuevo", "Listo", "Ejecutando", "Esperando", "Terminado"].map((nombre) => (
              <p key={nombre} className="rounded-full border border-slate-300 px-3 py-1 text-xs dark:border-slate-700">
                {nombre} {(estado?.procesos ?? []).filter((proceso) => proceso.estado === nombre).length}
              </p>
            ))}
          </div>
          {estado?.nota ? <p className="muted mt-1">{estado.nota}</p> : null}
          <div className="mt-4 flex flex-wrap items-center gap-2 text-xs" aria-label="Transiciones permitidas">
            {[
              ["Nuevo", "Listo"],
              ["Listo", "Ejecutando"],
              ["Ejecutando", "Listo"],
              ["Ejecutando", "Esperando"],
              ["Esperando", "Listo"],
              ["Ejecutando", "Terminado"],
            ].map(([desde, hacia]) => (
              <p key={`${desde}-${hacia}`} className="rounded border border-slate-300 px-2 py-1 dark:border-slate-700">
                {desde} → {hacia}
              </p>
            ))}
          </div>
          <p className="muted mt-1">Esas flechas son las transiciones válidas. El cambio ocurre al pulsar Aplicar, Pausar o Reanudar.</p>
          <div className="mt-4 max-w-md">
            <VisorPieza
              pieza="cpu"
              tinte={(() => {
                const carga = (estado?.procesos ?? [])
                  .filter((proceso) => proceso.estado === "Ejecutando")
                  .reduce((suma, proceso) => suma + proceso.cpu, 0);
                return carga >= 80 ? "#ef4444" : carga >= 50 ? "#f59e0b" : "#e2e8f0";
              })()}
              texto="El color suma la CPU didáctica de los procesos en Ejecutando. Crear o cambiar de estado lo actualiza."
            />
          </div>
        </div>
        <button type="button" className="btn-ghost" onClick={() => reiniciar().catch((motivo: Error) => setError(motivo.message))}>
          Reiniciar
        </button>
      </div>
      {error ? <p className="aviso aviso-error">{error}</p> : null}
      {aviso ? <p className={`aviso ${aviso.ok ? "aviso-ok" : "aviso-error"}`}>{aviso.texto}</p> : null}
      <form onSubmit={crear} className="panel grid gap-3 sm:grid-cols-2 lg:grid-cols-6 lg:items-end">
        <div className="lg:col-span-2">
          <label htmlFor="nombre" className="text-sm font-medium">
            Nombre del proceso
          </label>
          <input id="nombre" className="field mt-1" value={nombre} onChange={(evento) => setNombre(evento.target.value)} />
        </div>
        <label className="text-sm" htmlFor="cpu">
          CPU %
          <input id="cpu" className="field mt-1" inputMode="numeric" value={cpu} onChange={(evento) => setCpu(evento.target.value)} />
        </label>
        <label className="text-sm" htmlFor="memoria">
          Memoria MB
          <input id="memoria" className="field mt-1" inputMode="numeric" value={memoria} onChange={(evento) => setMemoria(evento.target.value)} />
        </label>
        <label className="text-sm" htmlFor="prioridad-nueva">
          Prioridad
          <input
            id="prioridad-nueva"
            className="field mt-1"
            inputMode="numeric"
            value={prioridadNueva}
            onChange={(evento) => setPrioridadNueva(evento.target.value)}
          />
        </label>
        <label className="flex items-center gap-2 text-sm" htmlFor="esencial">
          <input id="esencial" type="checkbox" checked={esencial} onChange={(evento) => setEsencial(evento.target.checked)} />
          Esencial
        </label>
        <button className="btn" type="submit">
          Crear
        </button>
      </form>
      <div className="space-y-3">
        {(estado?.procesos ?? []).map((proceso) => (
          <article key={proceso.id} className="panel flex flex-col gap-3 sm:flex-row sm:items-end">
            <div className="flex-1">
              <h2 className="font-medium">
                PID {proceso.id} — {proceso.nombre}
              </h2>
              <p className="muted">
                {proceso.estado} · CPU {proceso.cpu} % · {proceso.memoria_mb} MB · prioridad {proceso.prioridad} · {proceso.tipo} ·{" "}
                {proceso.esencial ? "esencial" : "no esencial"} · turnos {proceso.turnos}
              </p>
            </div>
            <label className="text-sm" htmlFor={`destino-${proceso.id}`}>
              Siguiente estado
              <select
                id={`destino-${proceso.id}`}
                className="field mt-1"
                value={destinos[proceso.id] ?? ""}
                onChange={(evento) => setDestinos({ ...destinos, [proceso.id]: evento.target.value })}
              >
                <option value="">Elegir</option>
                {(estado?.estados ?? [])
                  .filter((item) => item !== proceso.estado)
                  .map((item) => (
                    <option key={item} value={item}>
                      {item}
                    </option>
                  ))}
              </select>
            </label>
            <button
              type="button"
              className="btn"
              onClick={() =>
                operar("/api/v1/lab/processes/transition", { procesoId: proceso.id, destino: destinos[proceso.id] ?? "" })
              }
              disabled={!destinos[proceso.id]}
            >
              Aplicar
            </button>
            <button type="button" className="btn-ghost" onClick={() => operar("/api/v1/lab/processes/pause", { procesoId: proceso.id })}>
              Pausar
            </button>
            <button type="button" className="btn-ghost" onClick={() => operar("/api/v1/lab/processes/resume", { procesoId: proceso.id })}>
              Reanudar
            </button>
            <label className="text-sm" htmlFor={`prioridad-${proceso.id}`}>
              Prioridad
              <input
                id={`prioridad-${proceso.id}`}
                className="field mt-1 w-20"
                inputMode="numeric"
                value={prioridades[proceso.id] ?? String(proceso.prioridad)}
                onChange={(evento) => setPrioridades({ ...prioridades, [proceso.id]: evento.target.value })}
              />
            </label>
            <button
              type="button"
              className="btn-ghost"
              onClick={() =>
                operar("/api/v1/lab/processes/priority", {
                  procesoId: proceso.id,
                  prioridad: Number(prioridades[proceso.id] ?? proceso.prioridad),
                })
              }
            >
              Guardar
            </button>
          </article>
        ))}
      </div>
      <section className="panel">
        <h2 className="font-medium">Historial</h2>
        <ul className="mt-3 space-y-2">
          {(estado?.historial ?? []).length === 0 ? <li className="muted">Todavía no hay eventos.</li> : null}
          {(estado?.historial ?? []).map((evento, indice) => (
            <li key={`${evento.proceso_id}-${indice}`} className="text-sm">
              PID {evento.proceso_id}: {evento.desde || "inicio"} → {evento.hacia}. {evento.explicacion}
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}
