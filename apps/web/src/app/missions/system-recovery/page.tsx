"use client";

import { useEffect, useState } from "react";
import dynamic from "next/dynamic";
import { api } from "@/lib/api";

const Escena = dynamic(() => import("../../lab/architecture/escena"), {
  ssr: false,
  loading: () => <p className="p-5 text-sm text-slate-300">Cargando la escena local…</p>,
});

type Proceso = { id: number; nombre: string; cpu: number; ram_gb: number; esencial: boolean; activo: boolean };
type Mision = {
  estado: string;
  nota: string;
  cpu: number;
  ram_capacidad_gb: number;
  ram_solicitada_gb: number;
  procesos: Proceso[];
  pistas_usadas: number;
  pistas_disponibles: number;
  errores: number;
  recompensa_entregada: boolean;
  informe?: string;
};
type Evaluacion = Mision & {
  pista?: string;
  xp_otorgada?: number;
  rubrica?: { puntos: number; suficiente: boolean };
};

const RUTA = "/api/v1/missions/system-recovery";

export default function MisionRecuperacion() {
  const [mision, setMision] = useState<Mision | null>(null);
  const [aviso, setAviso] = useState<{ ok: boolean; texto: string } | null>(null);
  const [justificacion, setJustificacion] = useState("");
  const [error, setError] = useState("");
  const [pieza, setPieza] = useState<"cpu" | "ram" | "ssd" | "placa">("cpu");

  async function cargar() {
    const respuesta = await api<Mision>(RUTA);
    setMision(respuesta.datos);
  }

  useEffect(() => {
    cargar().catch((motivo: Error) => setError(motivo.message));
  }, []);

  async function actuar(ruta: string, cuerpo?: unknown) {
    setError("");
    const respuesta = await api<Evaluacion>(ruta, {
      method: "POST",
      body: cuerpo ? JSON.stringify(cuerpo) : undefined,
    });
    setAviso({ ok: respuesta.ok, texto: respuesta.mensaje });
    setMision(respuesta.datos);
    return respuesta;
  }

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-semibold">Misión 01 · Recuperación del sistema</h1>
        <p className="muted mt-2">
          La computadora está lenta. Identifica el proceso responsable y conserva los procesos esenciales.
        </p>
      </div>
      {error ? <p className="aviso aviso-error">{error}</p> : null}
      {aviso ? <p className={`aviso ${aviso.ok ? "aviso-ok" : "aviso-error"}`}>{aviso.texto}</p> : null}
      {mision ? (
        <>
          <p className="muted">{mision.nota}</p>
          <section className="grid gap-4 sm:grid-cols-3">
            <article className="panel">
              <p className="muted">CPU del enunciado</p>
              <p className="mt-2 text-2xl font-semibold">{mision.cpu} %</p>
            </article>
            <article className="panel">
              <p className="muted">RAM del enunciado</p>
              <p className="mt-2 text-2xl font-semibold">
                {mision.ram_solicitada_gb} / {mision.ram_capacidad_gb} GB
              </p>
            </article>
            <article className="panel">
              <p className="muted">Estado</p>
              <p className="mt-2 text-2xl font-semibold">{mision.estado}</p>
              <p className="muted mt-1">Errores registrados: {mision.errores}</p>
            </article>
          </section>
          <section className="overflow-hidden rounded-2xl border border-slate-800 bg-[#07111f]">
            <div className="h-64">
              <Escena pieza={pieza} explosion={false} cpu={mision.cpu} reinicio={0} onSelect={setPieza} />
            </div>
            <p className="px-4 py-3 text-sm text-slate-300">
              El color del procesador sale de los {mision.cpu} % de esta misión. Finalizar un proceso abajo cambia la misma escena. La pieza elegida es {pieza}.
            </p>
          </section>
          <div className="flex flex-wrap gap-2">
            <button type="button" className="btn" onClick={() => actuar(`${RUTA}/start`).catch((motivo: Error) => setError(motivo.message))}>
              {mision.estado === "AVAILABLE" ? "Empezar" : "Reiniciar escenario"}
            </button>
            <button
              type="button"
              className="btn-ghost"
              onClick={() => actuar(`${RUTA}/hint`).catch((motivo: Error) => setError(motivo.message))}
              disabled={mision.estado !== "IN_PROGRESS"}
            >
              Pista {mision.pistas_usadas}/{mision.pistas_disponibles}
            </button>
          </div>
          <div className="space-y-3">
            {mision.procesos.map((proceso) => (
              <article key={proceso.id} className="panel flex flex-col gap-3 sm:flex-row sm:items-center">
                <div className="flex-1">
                  <h2 className="font-medium">
                    PID {proceso.id} — {proceso.nombre}
                  </h2>
                  <p className="muted">
                    CPU {proceso.cpu} % · RAM {proceso.ram_gb} GB · {proceso.esencial ? "Esencial" : "No esencial"} · {proceso.activo ? "Activo" : "Finalizado"}
                  </p>
                </div>
                <button
                  type="button"
                  className="btn"
                  disabled={!proceso.activo || mision.estado !== "IN_PROGRESS"}
                  onClick={() =>
                    actuar(`${RUTA}/terminate`, { procesoId: proceso.id }).catch((motivo: Error) => setError(motivo.message))
                  }
                >
                  Finalizar
                </button>
              </article>
            ))}
          </div>
          <form
            className="panel space-y-3"
            onSubmit={(evento) => {
              evento.preventDefault();
              actuar(`${RUTA}/evaluate`, { justificacion }).catch((motivo: Error) => setError(motivo.message));
            }}
          >
            <label htmlFor="justificacion" className="text-sm font-medium">
              Justifica tu decisión
            </label>
            <textarea
              id="justificacion"
              className="field min-h-24"
              value={justificacion}
              maxLength={1000}
              onChange={(evento) => setJustificacion(evento.target.value)}
            />
            <button className="btn" type="submit" disabled={mision.estado === "AVAILABLE"}>
              Evaluar
            </button>
            {mision.informe ? <p className="text-sm">{mision.informe}</p> : null}
          </form>
        </>
      ) : (
        <p className="muted">Cargando la misión…</p>
      )}
    </div>
  );
}
