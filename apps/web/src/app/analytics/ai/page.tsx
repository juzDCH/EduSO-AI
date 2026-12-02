"use client";

import { FormEvent, useEffect, useState } from "react";
import { api } from "@/lib/api";
import { ModelosExtra } from "@/components/modelos-extra";

type Comparacion = {
  modelo: string;
  f1_macro_media: number;
  f1_macro_desviacion: number;
  accuracy_media: number;
};

type Metricas = {
  generado_utc?: string;
  total_ejemplos?: number;
  ejemplos_entrenamiento?: number;
  ejemplos_prueba?: number;
  semilla?: number;
  modelo_elegido?: string;
  accuracy?: number;
  precision_macro?: number;
  recall_macro?: number;
  f1_macro?: number;
  comparacion_modelos?: Comparacion[];
  reporte_por_intencion?: Record<string, { precision: number; recall: number; "f1-score": number; support: number }>;
  umbral?: { recomendado?: number; criterio?: string };
  nota?: string;
  matriz_confusion?: Record<string, string>[];
  muestra_preprocesamiento?: { pregunta: string; intencion: string; texto_limpio: string }[];
};

function porcentaje(valor: number | undefined) {
  if (typeof valor !== "number") {
    return "—";
  }
  return `${(valor * 100).toFixed(1)} %`;
}

export default function Modelo() {
  const [metricas, setMetricas] = useState<Metricas | null>(null);
  const [error, setError] = useState("");
  const [pregunta, setPregunta] = useState("¿Qué es un proceso?");
  const [clasificacion, setClasificacion] = useState("");

  useEffect(() => {
    api<Metricas>("/api/v1/ai/metrics")
      .then((respuesta) => setMetricas(respuesta.datos))
      .catch((motivo: Error) => setError(motivo.message));
  }, []);

  if (error) {
    return <p className="aviso aviso-error">{error}</p>;
  }
  if (!metricas) {
    return <p className="muted">Cargando las métricas del entrenamiento…</p>;
  }

  const filas = Object.entries(metricas.reporte_por_intencion ?? {}).filter(
    (entrada): entrada is [string, { precision: number; recall: number; "f1-score": number; support: number }] => {
      const [intencion, fila] = entrada;
      return (
        intencion !== "accuracy" &&
        !intencion.includes("avg") &&
        typeof fila === "object" &&
        fila !== null &&
        "f1-score" in fila
      );
    },
  );

  const columnas = Object.keys(metricas.matriz_confusion?.[0] ?? {}).filter((columna) => columna !== "real");

  async function clasificar(evento: FormEvent) {
    evento.preventDefault();
    setClasificacion("");
    try {
      const respuesta = await api<{
        intencion: string;
        puntuacion: number;
        texto_normalizado: string;
        latencia_ms: number;
        nota: string;
      }>("/api/v1/ai/classify", { method: "POST", body: JSON.stringify({ pregunta }) });
      const datos = respuesta.datos;
      setClasificacion(
        `${datos.intencion} · puntuación ${(datos.puntuacion * 100).toFixed(1)} % · ${datos.latencia_ms} ms · «${datos.texto_normalizado}». ${datos.nota}`,
      );
    } catch (motivo) {
      setError(motivo instanceof Error ? motivo.message : "No se pudo clasificar.");
    }
  }

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-semibold">Modelo de IA</h1>
        <p className="muted mt-2">Cifras leídas de reports/metricas.json. No se recalculan en el navegador.</p>
      </div>
      {metricas.nota ? <p className="aviso aviso-ok">{metricas.nota}</p> : null}
      <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {[
          ["Accuracy", metricas.accuracy],
          ["Precision macro", metricas.precision_macro],
          ["Recall macro", metricas.recall_macro],
          ["F1 macro", metricas.f1_macro],
        ].map(([etiqueta, valor]) => (
          <article key={String(etiqueta)} className="panel">
            <p className="muted">{etiqueta}</p>
            <p className="mt-2 text-2xl font-semibold">{porcentaje(valor as number | undefined)}</p>
          </article>
        ))}
      </section>
      <section className="panel text-sm">
        <p>Modelo elegido: {metricas.modelo_elegido}</p>
        <p className="mt-1">
          Ejemplos: {metricas.total_ejemplos} · entrenamiento {metricas.ejemplos_entrenamiento} · prueba{" "}
          {metricas.ejemplos_prueba} · semilla {metricas.semilla}
        </p>
        <p className="muted mt-1">Generado: {metricas.generado_utc}</p>
        <p className="mt-2">
          Umbral recomendado: {metricas.umbral?.recomendado}. {metricas.umbral?.criterio}
        </p>
      </section>
      <section className="panel overflow-x-auto">
        <h2 className="font-medium">Comparación registrada</h2>
        <table className="mt-3 w-full text-left text-sm">
          <thead>
            <tr className="text-slate-500">
              <th className="py-2 pr-3 font-medium">Modelo</th>
              <th className="py-2 pr-3 font-medium">F1 macro</th>
              <th className="py-2 font-medium">Accuracy</th>
            </tr>
          </thead>
          <tbody>
            {(metricas.comparacion_modelos ?? []).map((fila) => (
              <tr key={fila.modelo} className="border-t border-slate-200 dark:border-slate-800">
                <td className="py-2 pr-3">{fila.modelo}</td>
                <td className="py-2 pr-3">{porcentaje(fila.f1_macro_media)}</td>
                <td className="py-2">{porcentaje(fila.accuracy_media)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
      <section className="panel overflow-x-auto">
        <h2 className="font-medium">Holdout por intención</h2>
        <table className="mt-3 w-full text-left text-sm">
          <thead>
            <tr className="text-slate-500">
              <th className="py-2 pr-3 font-medium">Intención</th>
              <th className="py-2 pr-3 font-medium">Precision</th>
              <th className="py-2 pr-3 font-medium">Recall</th>
              <th className="py-2 font-medium">F1</th>
            </tr>
          </thead>
          <tbody>
            {filas.map(([intencion, fila]) => (
              <tr key={intencion} className="border-t border-slate-200 dark:border-slate-800">
                <td className="py-2 pr-3">{intencion}</td>
                <td className="py-2 pr-3">{porcentaje(fila.precision)}</td>
                <td className="py-2 pr-3">{porcentaje(fila.recall)}</td>
                <td className="py-2">{porcentaje(fila["f1-score"])}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
      <section className="panel overflow-x-auto">
        <h2 className="font-medium">Matriz de confusión del holdout</h2>
        <table className="mt-3 w-full text-left text-sm">
          <thead>
            <tr className="text-slate-500">
              <th className="py-2 pr-3 font-medium">Real</th>
              {columnas.map((columna) => (
                <th key={columna} className="py-2 pr-3 font-medium">
                  {columna}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {(metricas.matriz_confusion ?? []).map((fila) => (
              <tr key={fila.real} className="border-t border-slate-200 dark:border-slate-800">
                <td className="py-2 pr-3">{fila.real}</td>
                {columnas.map((columna) => (
                  <td key={columna} className="py-2 pr-3">
                    {fila[columna]}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </section>
      <section className="panel overflow-x-auto">
        <h2 className="font-medium">Muestra de preprocesamiento</h2>
        <table className="mt-3 w-full text-left text-sm">
          <thead>
            <tr className="text-slate-500">
              <th className="py-2 pr-3 font-medium">Pregunta</th>
              <th className="py-2 pr-3 font-medium">Intención</th>
              <th className="py-2 font-medium">Texto limpio</th>
            </tr>
          </thead>
          <tbody>
            {(metricas.muestra_preprocesamiento ?? []).map((fila) => (
              <tr key={fila.pregunta} className="border-t border-slate-200 dark:border-slate-800">
                <td className="py-2 pr-3">{fila.pregunta}</td>
                <td className="py-2 pr-3">{fila.intencion}</td>
                <td className="py-2">{fila.texto_limpio}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
      <form className="panel space-y-3" onSubmit={clasificar}>
        <h2 className="font-medium">Probar el clasificador</h2>
        <label htmlFor="pregunta-modelo" className="text-sm">
          Pregunta
          <input id="pregunta-modelo" className="field mt-1" value={pregunta} onChange={(evento) => setPregunta(evento.target.value)} />
        </label>
        <button className="btn" type="submit">
          Clasificar
        </button>
        {clasificacion ? <p>{clasificacion}</p> : null}
      </form>
      <ModelosExtra />
    </div>
  );
}
