"use client";

import { FormEvent, useEffect, useState } from "react";
import dynamic from "next/dynamic";
import { api } from "@/lib/api";

const VisorPieza = dynamic(() => import("@/components/pieza-3d").then((mod) => mod.VisorPieza), {
  ssr: false,
  loading: () => <p className="text-sm text-slate-400">Cargando el modelo local…</p>,
});

type Bloque = { id: number; proceso_id: number; megabytes: number; inicio_mb?: number };
type Hueco = { inicio_mb: number; megabytes: number };
type Virtual = {
  nota: string;
  fallos: number;
  aciertos: number;
  intercambios: number;
  tabla: { pagina: number; marco: number | null; residente: boolean; en_intercambio: boolean }[];
  marcos: { marco: number; pagina: number | null }[];
  intercambio: { ranura: number; pagina: number }[];
  traduccion: { pagina: number; marco: number | null } | null;
};
type Memoria = {
  total_mb: number;
  usado_mb: number;
  libre_mb: number;
  presion?: boolean;
  bloques: Bloque[];
  huecos?: Hueco[];
};

export default function MemoriaPage() {
  const [memoria, setMemoria] = useState<Memoria | null>(null);
  const [procesoId, setProcesoId] = useState("1");
  const [megabytes, setMegabytes] = useState("10");
  const [aviso, setAviso] = useState<{ ok: boolean; texto: string } | null>(null);
  const [error, setError] = useState("");
  const [virtual, setVirtual] = useState<Virtual | null>(null);
  const [avisoVirtual, setAvisoVirtual] = useState<{ ok: boolean; texto: string } | null>(null);

  async function cargar() {
    const respuesta = await api<Memoria>("/api/v1/lab/memory");
    setMemoria(respuesta.datos);
  }

  async function cargarVirtual() {
    const respuesta = await api<Virtual>("/api/v1/lab/virtual-memory");
    setVirtual(respuesta.datos);
  }

  useEffect(() => {
    cargar().catch((motivo: Error) => setError(motivo.message));
    cargarVirtual().catch((motivo: Error) => setError(motivo.message));
  }, []);

  async function asignar(evento: FormEvent) {
    evento.preventDefault();
    setError("");
    try {
      const respuesta = await api<Memoria>("/api/v1/lab/memory/allocate", {
        method: "POST",
        body: JSON.stringify({ procesoId: Number(procesoId), megabytes: Number(megabytes) }),
      });
      setAviso({ ok: respuesta.ok, texto: respuesta.mensaje });
      setMemoria(respuesta.datos);
    } catch (motivo) {
      setError(motivo instanceof Error ? motivo.message : "No se pudo asignar memoria.");
    }
  }

  async function liberar(bloqueId: number) {
    const respuesta = await api<Memoria>("/api/v1/lab/memory/release", {
      method: "POST",
      body: JSON.stringify({ bloqueId }),
    });
    setAviso({ ok: respuesta.ok, texto: respuesta.mensaje });
    setMemoria(respuesta.datos);
  }

  const total = memoria?.total_mb ?? 100;
  const usado = memoria?.usado_mb ?? 0;
  const porcentaje = Math.min(100, Math.round((usado / total) * 100));
  const conDireccion = (memoria?.bloques ?? []).every((bloque) => bloque.inicio_mb != null);
  const tramos = conDireccion
    ? [
        ...(memoria?.bloques ?? []).map((bloque) => ({
          clave: `b-${bloque.id}`,
          inicio: bloque.inicio_mb ?? 0,
          megabytes: bloque.megabytes,
          texto: `${bloque.megabytes}`,
          clase: "bg-primary text-white",
        })),
        ...(memoria?.huecos ?? []).map((hueco) => ({
          clave: `h-${hueco.inicio_mb}`,
          inicio: hueco.inicio_mb,
          megabytes: hueco.megabytes,
          texto: hueco.megabytes >= 8 ? "libre" : "",
          clase: "bg-emerald-500/80 text-emerald-950",
        })),
      ].sort((uno, otro) => uno.inicio - otro.inicio)
    : [];

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-semibold">Memoria</h1>
        <p className="muted mt-2">Representación didáctica de {total} MB. No reproduce un gestor de memoria real.</p>
      </div>
      {error ? <p className="aviso aviso-error">{error}</p> : null}
      {aviso ? <p className={`aviso ${aviso.ok ? "aviso-ok" : "aviso-error"}`}>{aviso.texto}</p> : null}
      <section className="panel">
        <p className="text-sm">
          Usados {usado} MB · Libres {memoria?.libre_mb ?? total} MB
        </p>
        <div className="mt-3 h-3 overflow-hidden rounded-full bg-slate-200 dark:bg-slate-800" aria-hidden="true">
          <div className={`h-full ${memoria?.presion ? "bg-amber-500" : "bg-primary"}`} style={{ width: `${porcentaje}%` }} />
        </div>
        {tramos.length > 0 ? (
          <div className="mt-4 flex h-16 overflow-hidden rounded-lg border border-slate-200 dark:border-slate-700" aria-hidden="true">
            {tramos.map((tramo) => (
              <div
                key={tramo.clave}
                className={`flex items-center justify-center border-r border-white/40 text-xs ${tramo.clase}`}
                style={{ width: `${(tramo.megabytes / total) * 100}%` }}
              >
                {tramo.texto}
              </div>
            ))}
          </div>
        ) : (
          <div className="mt-4 flex h-48 flex-col-reverse overflow-hidden rounded-lg border border-slate-200 dark:border-slate-700" aria-hidden="true">
            <div className="bg-emerald-500/80" style={{ height: `${100 - porcentaje}%` }} />
            {(memoria?.bloques ?? []).map((bloque) => (
              <div
                key={bloque.id}
                className="flex items-center justify-center border-t border-white/30 bg-primary text-xs text-white"
                style={{ height: `${(bloque.megabytes / total) * 100}%` }}
              >
                {bloque.megabytes} MB
              </div>
            ))}
          </div>
        )}
        <p className="muted mt-2">
          Verde: libre. Azul: asignado. El mapa sigue el primer hueco del simulador, no un gestor real.
          {(memoria?.huecos?.length ?? 0) > 1
            ? ` Hay ${memoria?.huecos?.length} huecos: una petición puede no caber aunque la suma libre alcance.`
            : ""}
        </p>
        {memoria?.presion ? (
          <p className="mt-2 text-sm">La ocupación llega al 90 % de esta RAM didáctica. Liberar un bloque baja la presión.</p>
        ) : null}
        <div className="mt-4 grid gap-3 sm:grid-cols-2">
          <VisorPieza
            pieza="ram"
            tinte={memoria?.presion ? "#f59e0b" : usado > 0 ? "#2563eb" : "#34d399"}
            texto="El color del módulo sigue la ocupación de los 100 MB. El modelo no asigna memoria."
          />
          <VisorPieza
            pieza="ssd"
            tinte={(virtual?.intercambios ?? 0) > 0 ? "#f59e0b" : "#94a3b8"}
            texto={`Disco de intercambio didáctico: ${virtual?.intercambios ?? 0} páginas fuera de los marcos. No es el disco de esta computadora.`}
          />
        </div>
      </section>
      <form onSubmit={asignar} className="panel grid gap-3 sm:grid-cols-[1fr_1fr_auto] sm:items-end">
        <div>
          <label htmlFor="proceso" className="text-sm font-medium">
            Proceso
          </label>
          <input id="proceso" className="field mt-1" inputMode="numeric" value={procesoId} onChange={(evento) => setProcesoId(evento.target.value)} />
        </div>
        <div>
          <label htmlFor="mb" className="text-sm font-medium">
            Megabytes
          </label>
          <input id="mb" className="field mt-1" inputMode="numeric" value={megabytes} onChange={(evento) => setMegabytes(evento.target.value)} />
        </div>
        <button className="btn" type="submit">
          Asignar
        </button>
      </form>
      <ul className="space-y-3">
        {(memoria?.bloques ?? []).map((bloque) => (
          <li key={bloque.id} className="panel flex items-center justify-between gap-3">
            <p>
              Bloque {bloque.id} · proceso {bloque.proceso_id} · {bloque.megabytes} MB
              {bloque.inicio_mb != null ? ` · desde ${bloque.inicio_mb} MB` : ""}
            </p>
            <button type="button" className="btn-ghost" onClick={() => liberar(bloque.id).catch((motivo: Error) => setError(motivo.message))}>
              Liberar
            </button>
          </li>
        ))}
      </ul>
      <section className="panel space-y-3">
        <h2 className="font-medium">Memoria virtual</h2>
        <p className="muted">{virtual?.nota ?? "Cargando el modelo de páginas y marcos…"}</p>
        {avisoVirtual ? <p className={`aviso ${avisoVirtual.ok ? "aviso-ok" : "aviso-error"}`}>{avisoVirtual.texto}</p> : null}
        <p className="text-sm">
          Fallos {virtual?.fallos ?? 0} · aciertos {virtual?.aciertos ?? 0} · intercambios {virtual?.intercambios ?? 0}
          {virtual?.traduccion ? ` · última traducción: página ${virtual.traduccion.pagina} → marco ${virtual.traduccion.marco}` : ""}
        </p>
        <div className="grid grid-cols-2 gap-2 sm:grid-cols-4">
          {(virtual?.marcos ?? []).map((marco) => (
            <p key={marco.marco} className="rounded border border-slate-300 px-3 py-2 text-sm dark:border-slate-700">
              Marco {marco.marco}
              <span className="mt-1 block font-medium">{marco.pagina == null ? "libre" : `página ${marco.pagina}`}</span>
            </p>
          ))}
        </div>
        <p className="text-sm">
          Intercambio: {virtual?.intercambio.length ? virtual.intercambio.map((ranura) => `página ${ranura.pagina}`).join(", ") : "vacío"}
        </p>
        <div className="flex flex-wrap gap-2">
          {(virtual?.tabla ?? []).map((fila) => (
            <button
              key={fila.pagina}
              type="button"
              className={fila.residente ? "btn" : "btn-ghost"}
              onClick={() =>
                api<Virtual>("/api/v1/lab/virtual-memory/access", {
                  method: "POST",
                  body: JSON.stringify({ pagina: fila.pagina }),
                })
                  .then((respuesta) => {
                    setAvisoVirtual({ ok: respuesta.ok, texto: respuesta.mensaje });
                    setVirtual(respuesta.datos);
                  })
                  .catch((motivo: Error) => setError(motivo.message))
              }
            >
              Página {fila.pagina}
            </button>
          ))}
          <button
            type="button"
            className="btn-ghost"
            onClick={() =>
              api<Virtual>("/api/v1/lab/virtual-memory/reset", { method: "POST" })
                .then((respuesta) => {
                  setAvisoVirtual({ ok: respuesta.ok, texto: respuesta.mensaje });
                  setVirtual(respuesta.datos);
                })
                .catch((motivo: Error) => setError(motivo.message))
            }
          >
            Reiniciar páginas
          </button>
        </div>
      </section>
    </div>
  );
}
