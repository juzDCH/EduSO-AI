"use client";

import { FormEvent, useEffect, useState } from "react";
import { api } from "@/lib/api";

type Linea = {
  linea: string;
  ruta: string;
  ok: boolean;
  mensaje: string;
  salida: string;
  explicacion: string;
};

export default function TerminalPage() {
  const [linea, setLinea] = useState("");
  const [ruta, setRuta] = useState("/home/estudiante");
  const [historial, setHistorial] = useState<Linea[]>([]);
  const [error, setError] = useState("");

  useEffect(() => {
    api<{ ruta_actual: string; historial: Linea[] }>("/api/v1/lab/terminal")
      .then((respuesta) => {
        setRuta(respuesta.datos.ruta_actual);
        setHistorial(respuesta.datos.historial);
      })
      .catch((motivo: Error) => setError(motivo.message));
  }, []);

  async function ejecutar(evento: FormEvent) {
    evento.preventDefault();
    const comando = linea;
    setLinea("");
    setError("");
    try {
      const respuesta = await api<{ ruta_actual: string; historial: Linea[] }>("/api/v1/lab/terminal", {
        method: "POST",
        body: JSON.stringify({ linea: comando }),
      });
      setRuta(respuesta.datos.ruta_actual);
      setHistorial(respuesta.datos.historial);
    } catch (motivo) {
      setError(motivo instanceof Error ? motivo.message : "No se pudo ejecutar el comando.");
    }
  }

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-semibold">Terminal</h1>
        <p className="muted mt-2">
          help, pwd, ls, cd, mkdir, touch, cat, echo, cp, mv, rm, whoami, ps, top, free, df, kill, history y clear. Nada se ejecuta en tu computadora.
        </p>
      </div>
      {error ? <p className="aviso aviso-error">{error}</p> : null}
      <section className="overflow-hidden rounded-xl border border-slate-800 bg-ink text-slate-100">
        <div className="max-h-[28rem] space-y-3 overflow-auto p-4 font-mono text-sm" aria-live="polite">
          {historial.map((item, indice) => (
            <div key={`${item.linea}-${indice}`}>
              <p className="text-accent">
                {item.ruta}$ {item.linea}
              </p>
              {item.salida ? <pre className="whitespace-pre-wrap">{item.salida}</pre> : null}
              <p className={item.ok ? "text-slate-300" : "text-red-300"}>{item.ok ? item.explicacion : item.mensaje}</p>
            </div>
          ))}
        </div>
        <form onSubmit={ejecutar} className="flex gap-2 border-t border-slate-800 p-3">
          <label htmlFor="comando" className="sr-only">
            Comando
          </label>
          <span className="self-center font-mono text-sm text-accent">{ruta}$</span>
          <input
            id="comando"
            className="flex-1 bg-transparent font-mono text-sm outline-none"
            value={linea}
            list="comandos"
            autoComplete="off"
            onChange={(evento) => setLinea(evento.target.value)}
          />
          <datalist id="comandos">
            {["help", "pwd", "ls", "cd", "mkdir", "touch", "cat", "echo", "cp", "mv", "rm", "whoami", "ps", "top", "free", "df", "kill", "history", "clear"].map(
              (comando) => (
                <option key={comando} value={comando} />
              ),
            )}
          </datalist>
        </form>
      </section>
    </div>
  );
}
