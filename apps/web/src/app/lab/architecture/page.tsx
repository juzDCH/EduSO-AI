"use client";

import dynamic from "next/dynamic";
import Link from "next/link";
import { Component, useEffect, useState, type ReactNode } from "react";
import { api } from "@/lib/api";
import type { Pieza } from "./escena";

const Escena = dynamic(() => import("./escena"), {
  ssr: false,
  loading: () => <p className="p-5 text-sm text-slate-300">Cargando la escena WebGL…</p>,
});

const TEXTOS: Record<Pieza, { titulo: string; texto: string }> = {
  cpu: {
    titulo: "Procesador — CPU",
    texto:
      "Ejecuta instrucciones y realiza operaciones. El sistema operativo administra qué procesos utilizan sus recursos. El archivo muestra el encapsulado por las dos caras; no son dos procesadores.",
  },
  ram: {
    titulo: "Memoria RAM",
    texto: "Almacena temporalmente datos e instrucciones de los programas que se encuentran en uso.",
  },
  ssd: {
    titulo: "Almacenamiento — SSD",
    texto: "Conserva información de manera persistente, incluso cuando se apaga la computadora.",
  },
  placa: {
    titulo: "Placa madre",
    texto: "Interconecta los componentes físicos y permite la comunicación entre ellos.",
  },
};

const CAPACIDADES = [4, 8, 16] as const;
const RUTA = "/api/v1/missions/system-recovery";

type Proceso = {
  id: number;
  nombre: string;
  cpu: number;
  ram_gb: number;
  esencial: boolean;
  activo: boolean;
};

type Mision = {
  estado: string;
  nota: string;
  cpu: number;
  ram_capacidad_gb: number;
  ram_solicitada_gb: number;
  procesos: Proceso[];
};

function hayWebGL() {
  try {
    const lienzo = document.createElement("canvas");
    return Boolean(lienzo.getContext("webgl2") || lienzo.getContext("webgl"));
  } catch {
    return false;
  }
}

class FronteraWebGL extends Component<{ children: ReactNode; onError: () => void }, { fallo: boolean }> {
  state = { fallo: false };

  static getDerivedStateFromError() {
    return { fallo: true };
  }

  componentDidCatch() {
    this.props.onError();
  }

  render() {
    if (this.state.fallo) {
      return (
        <p className="p-5 text-sm text-amber-200">
          WebGL no pudo dibujar la escena. La vista isométrica sigue disponible.
        </p>
      );
    }
    return this.props.children;
  }
}

export default function Arquitectura() {
  const [pieza, setPieza] = useState<Pieza>("cpu");
  const [explosion, setExplosion] = useState(false);
  const [carga, setCarga] = useState(75);
  const [capacidad, setCapacidad] = useState<(typeof CAPACIDADES)[number]>(8);
  const [vista, setVista] = useState<"webgl" | "iso">("webgl");
  const [capa, setCapa] = useState<"hardware" | "software">("hardware");
  const [reinicio, setReinicio] = useState(0);
  const [mision, setMision] = useState<Mision | null>(null);
  const [aviso, setAviso] = useState<{ ok: boolean; texto: string } | null>(null);
  const [error, setError] = useState("");
  const demanda = Number(((capacidad * carga) / 100).toFixed(1));
  const presion = demanda > capacidad * 0.9;
  const ficha = TEXTOS[pieza];
  const separacion = explosion ? 28 : 0;
  const cpuMision = mision?.cpu ?? 0;

  useEffect(() => {
    if (!hayWebGL()) {
      setVista("iso");
    }
    api<Mision>(RUTA)
      .then((respuesta) => setMision(respuesta.datos))
      .catch((motivo: Error) => setError(motivo.message));
  }, []);

  async function actuar(ruta: string, cuerpo?: unknown) {
    setError("");
    const respuesta = await api<Mision>(ruta, {
      method: "POST",
      body: cuerpo ? JSON.stringify(cuerpo) : undefined,
    });
    setAviso({ ok: respuesta.ok, texto: respuesta.mensaje });
    setMision(respuesta.datos);
  }

  function restablecer() {
    setPieza("cpu");
    setExplosion(false);
    setCarga(75);
    setCapacidad(8);
    setReinicio((valor) => valor + 1);
  }

  return (
    <div className="space-y-4">
      <section className="overflow-hidden rounded-2xl border border-slate-800 bg-[#07111f] text-slate-100">
        <div className="flex items-start justify-between gap-3 px-5 pt-5">
          <div>
            <h1 className="text-lg font-semibold">Computer Architecture Explorer</h1>
            <p className="text-sm text-slate-400">
              Los modelos están guardados en el proyecto. Si uno no carga, esa pieza vuelve a la caja. Orbitar no cambia la misión; finalizar un proceso sí.
            </p>
          </div>
          <button type="button" className="btn-ghost" onClick={restablecer} aria-label="Restablecer la escena">
            Restablecer
          </button>
        </div>
        <div className="mt-3 flex flex-wrap gap-4 px-5 text-sm">
          <button type="button" className={vista === "webgl" ? "font-semibold" : "text-slate-400"} onClick={() => setVista("webgl")}>
            WebGL
          </button>
          <button type="button" className={vista === "iso" ? "font-semibold" : "text-slate-400"} onClick={() => setVista("iso")}>
            Isométrica
          </button>
          <button type="button" className={explosion ? "text-slate-400" : "font-semibold"} onClick={() => setExplosion(false)}>
            Ensamblado
          </button>
          <button type="button" className={explosion ? "font-semibold" : "text-slate-400"} onClick={() => setExplosion(true)}>
            Explosionado
          </button>
          <button type="button" className={capa === "hardware" ? "font-semibold" : "text-slate-400"} onClick={() => setCapa("hardware")}>
            Hardware
          </button>
          <button type="button" className={capa === "software" ? "font-semibold" : "text-slate-400"} onClick={() => setCapa("software")}>
            Software
          </button>
        </div>
        {vista === "webgl" ? (
          <div className="relative h-80">
            <FronteraWebGL onError={() => setVista("iso")}>
              <Escena
                pieza={pieza}
                explosion={explosion}
                cpu={cpuMision}
                reinicio={reinicio}
                onSelect={setPieza}
              />
            </FronteraWebGL>
            <p className="pointer-events-none absolute bottom-4 left-5 text-sm">
              Misión · CPU {mision ? `${mision.cpu}%` : "…"} · RAM {mision ? `${mision.ram_solicitada_gb}/${mision.ram_capacidad_gb} GB` : "…"}
            </p>
            <p className="pointer-events-none absolute bottom-4 right-5 text-sm text-slate-300">Arrastra para orbitar · rueda para zoom</p>
          </div>
        ) : (
          <div className="relative mx-auto h-80 max-w-xl [perspective:900px]">
            <div
              className="absolute left-1/2 top-16 h-56 w-80 -translate-x-1/2 motion-reduce:transition-none [transform:rotateX(58deg)_rotateZ(-32deg)]"
              style={{ transformStyle: "preserve-3d" }}
            >
              <button
                type="button"
                aria-pressed={pieza === "placa"}
                onClick={() => setPieza("placa")}
                className={`absolute inset-0 rounded-sm border-2 bg-[#0c1b2a] ${pieza === "placa" ? "border-cyan-300" : "border-cyan-800"}`}
              >
                <span className="sr-only">Placa madre</span>
              </button>
              <button
                type="button"
                aria-pressed={pieza === "cpu"}
                onClick={() => setPieza("cpu")}
                className={`absolute left-8 top-8 flex h-24 w-28 items-center justify-center border-2 bg-slate-200 text-sm font-semibold text-slate-900 motion-reduce:transition-none ${pieza === "cpu" ? "border-white" : "border-sky-300"}`}
                style={{ transform: `translate3d(${-separacion}px, ${-separacion}px, ${separacion}px)` }}
              >
                CPU
              </button>
              <button
                type="button"
                aria-pressed={pieza === "ram"}
                onClick={() => setPieza("ram")}
                className={`absolute right-8 top-6 flex h-10 w-36 items-center justify-center border-2 bg-emerald-400 text-xs font-semibold text-emerald-950 motion-reduce:transition-none ${pieza === "ram" ? "border-white" : "border-emerald-200"}`}
                style={{ transform: `translate3d(${separacion}px, ${-separacion}px, ${separacion}px)` }}
              >
                RAM
              </button>
              <button
                type="button"
                aria-pressed={pieza === "ssd"}
                onClick={() => setPieza("ssd")}
                className={`absolute bottom-8 left-16 flex h-20 w-40 items-center justify-center border-2 bg-slate-700 text-sm font-semibold motion-reduce:transition-none ${pieza === "ssd" ? "border-white" : "border-slate-400"}`}
                style={{ transform: `translate3d(0px, ${separacion}px, ${separacion}px)` }}
              >
                SSD
              </button>
            </div>
            <p className="absolute bottom-4 left-5 text-sm">
              Misión · CPU {mision ? `${mision.cpu}%` : "…"}
            </p>
            <p className="absolute bottom-4 right-5 text-sm text-slate-300">EduSO AI</p>
          </div>
        )}
        <div className="flex items-center gap-3 px-5 pt-3 text-xs text-slate-300">
          <span>CPU</span>
          <span
            className="h-0.5 flex-1 bg-cyan-400/80 motion-safe:animate-pulse motion-reduce:animate-none"
            style={{ animationDuration: `${Math.max(0.45, 2.2 - cpuMision / 60)}s` }}
          />
          <span>RAM</span>
          <span
            className="h-0.5 flex-1 bg-cyan-400/80 motion-safe:animate-pulse motion-reduce:animate-none"
            style={{ animationDuration: `${Math.max(0.6, 2.6 - cpuMision / 70)}s` }}
          />
          <span>SSD</span>
        </div>
        <p className="px-5 pb-3 text-xs text-slate-400">
          La trayectoria es didáctica. No mide buses ni tiempos reales. Con movimiento reducido, la línea queda quieta.
        </p>
        {capa === "software" ? (
          <div className="mx-5 mb-4 rounded border border-violet-400/40 p-3 text-sm">
            <p className="font-medium">Capa de software</p>
            <p className="text-slate-400">El kernel y los procesos no son piezas de la placa. Salen de la misión.</p>
            <ul className="mt-2 space-y-1">
              {(mision?.procesos ?? []).map((proceso) => (
                <li key={proceso.id}>
                  PID {proceso.id} — {proceso.nombre} · CPU {proceso.cpu}% · {proceso.activo ? "activo" : "finalizado"}
                  {proceso.esencial ? " · esencial" : ""}
                </li>
              ))}
            </ul>
          </div>
        ) : null}
      </section>

      <div className="grid grid-cols-2 gap-2 sm:grid-cols-4" role="tablist" aria-label="Componentes">
        {(
          [
            ["cpu", "CPU"],
            ["ram", "RAM"],
            ["ssd", "SSD"],
            ["placa", "Placa madre"],
          ] as const
        ).map(([id, etiqueta]) => (
          <button
            key={id}
            type="button"
            role="tab"
            aria-selected={pieza === id}
            className={pieza === id ? "btn" : "btn-ghost"}
            onClick={() => setPieza(id)}
          >
            {etiqueta}
          </button>
        ))}
      </div>

      <section className="panel">
        <h2 className="font-medium">{ficha.titulo}</h2>
        <p className="muted mt-2">{ficha.texto}</p>
        {pieza === "cpu" && mision ? (
          <p className="mt-2 text-sm">
            En la misión, la CPU del enunciado es {mision.cpu} %. El color del procesador en WebGL sale de esa cifra.
          </p>
        ) : null}
        {pieza === "ram" && mision ? (
          <p className="mt-2 text-sm">
            El enunciado pide {mision.ram_solicitada_gb} GB de {mision.ram_capacidad_gb} GB. Cada proceso trae su RAM fija del escenario.
          </p>
        ) : null}
      </section>

      {error ? <p className="aviso aviso-error">{error}</p> : null}
      {aviso ? <p className={`aviso ${aviso.ok ? "aviso-ok" : "aviso-error"}`}>{aviso.texto}</p> : null}

      <section className="panel space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <h2 className="font-medium">Misión de recuperación</h2>
          <button
            type="button"
            className="btn"
            onClick={() => actuar(`${RUTA}/start`).catch((motivo: Error) => setError(motivo.message))}
          >
            {mision?.estado === "AVAILABLE" ? "Empezar misión" : "Reiniciar escenario"}
          </button>
        </div>
        <p className="muted text-sm">{mision?.nota ?? "Cargando el escenario de la misión…"}</p>
        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <p className="muted">CPU del enunciado</p>
            <p className="mt-1 text-3xl font-semibold">{mision ? `${mision.cpu}%` : "…"}</p>
          </div>
          <div>
            <p className="muted">RAM del enunciado</p>
            <p className="mt-1 text-3xl font-semibold">
              {mision ? `${mision.ram_solicitada_gb} / ${mision.ram_capacidad_gb} GB` : "…"}
            </p>
          </div>
        </div>
        <div className="space-y-2">
          {mision?.procesos.map((proceso) => (
            <div key={proceso.id} className="flex flex-col gap-2 rounded-lg border border-slate-200 p-3 text-sm dark:border-slate-800 sm:flex-row sm:items-center">
              <p className="flex-1">
                PID {proceso.id} — {proceso.nombre} · CPU {proceso.cpu}% · RAM {proceso.ram_gb} GB ·{" "}
                {proceso.esencial ? "Esencial" : "No esencial"} · {proceso.activo ? "Activo" : "Finalizado"}
              </p>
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
            </div>
          ))}
        </div>
      </section>

      <section className="panel space-y-4">
        <div className="flex items-center justify-between gap-3 text-sm">
          <label htmlFor="carga">Predicción local de carga (no cambia la misión)</label>
          <span>{carga}%</span>
        </div>
        <input
          id="carga"
          type="range"
          min={0}
          max={100}
          value={carga}
          onChange={(evento) => setCarga(Number(evento.target.value))}
          className="w-full"
        />
        <fieldset>
          <legend className="text-sm">Capacidad para la predicción</legend>
          <div className="mt-2 flex flex-wrap gap-4">
            {CAPACIDADES.map((opcion) => (
              <label key={opcion} className="flex items-center gap-2 text-sm">
                <input
                  type="radio"
                  name="capacidad"
                  checked={capacidad === opcion}
                  onChange={() => setCapacidad(opcion)}
                />
                {opcion} GB
              </label>
            ))}
          </div>
        </fieldset>
        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <p className="muted">Carga predicha</p>
            <p className="mt-1 text-3xl font-semibold">{carga}%</p>
            <div className="mt-2 h-2 overflow-hidden rounded-full bg-slate-200 dark:bg-slate-800">
              <div className="h-full bg-primary" style={{ width: `${carga}%` }} />
            </div>
          </div>
          <div>
            <p className="muted">Demanda predicha</p>
            <p className="mt-1 text-3xl font-semibold">{demanda} GB</p>
            <div className="mt-2 h-2 overflow-hidden rounded-full bg-slate-200 dark:bg-slate-800">
              <div
                className={`h-full ${presion ? "bg-amber-500" : "bg-emerald-500"}`}
                style={{ width: `${Math.min(100, (demanda / capacidad) * 100)}%` }}
              />
            </div>
          </div>
        </div>
        <p className="text-sm">
          <span className="font-medium">Predicción. </span>
          {presion
            ? "Con esa carga, la demanda se acerca o supera la capacidad elegida."
            : "Con esa carga, la capacidad elegida alcanza."}
          {" "}Esta frase sale de la regla de los controles. La CPU y la RAM de arriba salen de la misión.
        </p>
        <div className="flex flex-wrap gap-2">
          <Link className="btn-ghost" href="/tutor">
            Preguntar al tutor
          </Link>
          <Link className="btn-ghost" href="/lab/memory">
            Abrir memoria
          </Link>
          <Link className="btn-ghost" href="/missions/system-recovery">
            Misión de recuperación
          </Link>
        </div>
      </section>
    </div>
  );
}
