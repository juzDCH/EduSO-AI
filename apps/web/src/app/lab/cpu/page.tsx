"use client";

import { FormEvent, useEffect, useState } from "react";
import dynamic from "next/dynamic";
import { api } from "@/lib/api";

const VisorPieza = dynamic(() => import("@/components/pieza-3d").then((mod) => mod.VisorPieza), {
  ssr: false,
  loading: () => <p className="text-sm text-slate-400">Cargando el modelo local…</p>,
});

type Trabajo = { id: string; llegada: number; rafaga: number; prioridad: number };
type Fila = { id: string; espera: number; retorno: number; respuesta: number };
type Segmento = { id: string; inicio: number; fin: number };
type Plan = {
  algoritmo: string;
  supuesto: string;
  gantt: Segmento[];
  procesos: Fila[];
  espera_promedio: number;
  retorno_promedio: number;
};

const INICIALES: Trabajo[] = [
  { id: "A", llegada: 0, rafaga: 4, prioridad: 1 },
  { id: "B", llegada: 0, rafaga: 3, prioridad: 2 },
];

export default function Planificacion() {
  const [trabajos, setTrabajos] = useState<Trabajo[]>(INICIALES);
  const [quantum, setQuantum] = useState("2");
  const [planes, setPlanes] = useState<Plan[]>([]);
  const [error, setError] = useState("");
  const [reloj, setReloj] = useState(0);
  const [reproduciendo, setReproduciendo] = useState(false);
  const [algoritmoActivo, setAlgoritmoActivo] = useState("FCFS");
  const [velocidad, setVelocidad] = useState(700);

  function cambiar(indice: number, campo: keyof Trabajo, valor: string) {
    setTrabajos(
      trabajos.map((trabajo, posicion) =>
        posicion === indice
          ? { ...trabajo, [campo]: campo === "id" ? valor : Number(valor) }
          : trabajo,
      ),
    );
  }

  async function comparar(evento: FormEvent) {
    evento.preventDefault();
    setError("");
    try {
      const respuestas = await Promise.all(
        ["FCFS", "SJF", "RR", "PRIORIDAD"].map((algoritmo) =>
          api<Plan>("/api/v1/lab/cpu", {
            method: "POST",
            body: JSON.stringify({
              algoritmo,
              quantum: Number(quantum),
              trabajos,
            }),
          }),
        ),
      );
      setPlanes(respuestas.map((respuesta) => respuesta.datos));
      setReloj(0);
      setReproduciendo(false);
    } catch (motivo) {
      setError(motivo instanceof Error ? motivo.message : "No se pudo planificar.");
    }
  }

  const fin = Math.max(1, ...planes.flatMap((plan) => plan.gantt.map((segmento) => segmento.fin)));
  const planActivo = planes.find((plan) => plan.algoritmo === algoritmoActivo) ?? planes[0];
  const finActivo = planActivo ? Math.max(0, ...planActivo.gantt.map((segmento) => segmento.fin)) : 0;

  useEffect(() => {
    if (!reproduciendo || !planActivo) {
      return;
    }
    if (reloj >= finActivo) {
      setReproduciendo(false);
      return;
    }
    const temporizador = window.setTimeout(() => setReloj((valor) => valor + 1), velocidad);
    return () => window.clearTimeout(temporizador);
  }, [reproduciendo, reloj, velocidad, planActivo, finActivo]);

  function enCpu(plan: Plan) {
    return plan.gantt.find((segmento) => segmento.inicio <= reloj && reloj < segmento.fin)?.id;
  }

  function listos(plan: Plan) {
    const corriendo = enCpu(plan);
    return trabajos.filter((trabajo) => {
      if (trabajo.llegada > reloj || trabajo.id === corriendo) {
        return false;
      }
      const usado = plan.gantt
        .filter((segmento) => segmento.id === trabajo.id && segmento.inicio < reloj)
        .reduce((suma, segmento) => suma + (Math.min(segmento.fin, reloj) - segmento.inicio), 0);
      return usado < trabajo.rafaga;
    });
  }

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-semibold">Planificación de CPU</h1>
        <p className="muted mt-2">
          FCFS y SJF no expulsan. Round Robin usa el quantum. La prioridad no expulsiva atiende antes el número menor.
        </p>
      </div>
      {error ? <p className="aviso aviso-error">{error}</p> : null}
      <form onSubmit={comparar} className="panel space-y-3">
        {trabajos.map((trabajo, indice) => (
          <div key={indice} className="grid gap-2 sm:grid-cols-4">
            <input aria-label={`Identificador ${indice + 1}`} className="field" value={trabajo.id} onChange={(evento) => cambiar(indice, "id", evento.target.value)} />
            <input aria-label={`Llegada ${indice + 1}`} className="field" inputMode="numeric" value={trabajo.llegada} onChange={(evento) => cambiar(indice, "llegada", evento.target.value)} />
            <input aria-label={`Ráfaga ${indice + 1}`} className="field" inputMode="numeric" value={trabajo.rafaga} onChange={(evento) => cambiar(indice, "rafaga", evento.target.value)} />
            <input aria-label={`Prioridad ${indice + 1}`} className="field" inputMode="numeric" value={trabajo.prioridad} onChange={(evento) => cambiar(indice, "prioridad", evento.target.value)} />
          </div>
        ))}
        <div className="flex flex-wrap items-end gap-3">
          <label className="text-sm" htmlFor="quantum">
            Quantum
            <input id="quantum" className="field mt-1" inputMode="numeric" value={quantum} onChange={(evento) => setQuantum(evento.target.value)} />
          </label>
          <button
            type="button"
            className="btn-ghost"
            onClick={() => setTrabajos([...trabajos, { id: String.fromCharCode(65 + trabajos.length), llegada: 0, rafaga: 1, prioridad: 0 }])}
          >
            Agregar
          </button>
          <button className="btn" type="submit">
            Comparar
          </button>
        </div>
        <p className="muted text-sm">Cambiar los números no mueve el reloj. Hay que comparar de nuevo: el Gantt se calcula otra vez y el reloj vuelve a cero.</p>
      </form>
      {planActivo ? (
        <section className="panel space-y-3">
          <h2 className="font-medium">Reloj lógico</h2>
          <p className="muted">
            t = {reloj}. La velocidad solo cambia la animación. El tramo activo sale del Gantt calculado.
          </p>
          <div className="flex flex-wrap items-center gap-2">
            <label className="text-sm" htmlFor="algoritmo-activo">
              Algoritmo
              <select
                id="algoritmo-activo"
                className="field mt-1"
                value={planActivo.algoritmo}
                onChange={(evento) => {
                  setAlgoritmoActivo(evento.target.value);
                  setReloj(0);
                  setReproduciendo(false);
                }}
              >
                {planes.map((plan) => (
                  <option key={plan.algoritmo}>{plan.algoritmo}</option>
                ))}
              </select>
            </label>
            <button
              type="button"
              className="btn"
              onClick={() => {
                if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
                  setReproduciendo(false);
                  return;
                }
                setReproduciendo((valor) => !valor);
              }}
            >
              {reproduciendo ? "Pausa" : "Reproducir"}
            </button>
            <button
              type="button"
              className="btn-ghost"
              onClick={() => {
                setReproduciendo(false);
                setReloj((valor) => Math.min(finActivo, valor + 1));
              }}
            >
              Paso
            </button>
            <button
              type="button"
              className="btn-ghost"
              onClick={() => {
                setReproduciendo(false);
                setReloj(0);
              }}
            >
              Reiniciar reloj
            </button>
            <label className="text-sm" htmlFor="velocidad">
              Milisegundos por unidad
              <input
                id="velocidad"
                className="field mt-1 w-24"
                inputMode="numeric"
                value={velocidad}
                onChange={(evento) => setVelocidad(Math.max(200, Number(evento.target.value) || 700))}
              />
            </label>
          </div>
          <p className="text-sm">
            En CPU: {enCpu(planActivo) ?? "ninguno"}. Listos: {listos(planActivo).map((trabajo) => trabajo.id).join(", ") || "ninguno"}.
          </p>
          <VisorPieza
            pieza="cpu"
            tinte={enCpu(planActivo) ? "#2563eb" : "#94a3b8"}
            texto={
              enCpu(planActivo)
                ? `El modelo se enciende porque el reloj lógico tiene a ${enCpu(planActivo)} en CPU. No mide esta computadora.`
                : "El modelo queda apagado cuando el reloj no tiene un proceso en CPU."
            }
          />
        </section>
      ) : null}
      {planes.map((plan) => (
        <section key={plan.algoritmo} className="panel space-y-3">
          <h2 className="font-medium">{plan.algoritmo}</h2>
          <p className="muted">{plan.supuesto}</p>
          <div className="flex h-8 overflow-hidden rounded bg-slate-200 dark:bg-slate-800">
            {plan.gantt.map((segmento) => (
              <div
                key={`${segmento.id}-${segmento.inicio}`}
                className="flex items-center justify-center border-r border-white text-xs text-white dark:border-ink"
                style={{
                  width: `${((segmento.fin - segmento.inicio) / fin) * 100}%`,
                  background: plan.algoritmo === planActivo?.algoritmo && segmento.inicio <= reloj && reloj < segmento.fin ? "#F59E0B" : "#2563EB",
                }}
              >
                {segmento.id}
              </div>
            ))}
          </div>
          <p className="text-sm">
            Espera promedio {plan.espera_promedio.toFixed(2)} · retorno promedio {plan.retorno_promedio.toFixed(2)}
          </p>
          <ul className="text-sm">
            {plan.procesos.map((fila) => (
              <li key={fila.id}>
                {fila.id}: espera {fila.espera}, retorno {fila.retorno}, respuesta {fila.respuesta}
              </li>
            ))}
          </ul>
        </section>
      ))}
    </div>
  );
}
