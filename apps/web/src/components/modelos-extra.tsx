"use client";

import { FormEvent, useEffect, useState } from "react";
import { api, API_URL, guardarSesion } from "@/lib/api";

type Reporte = { accuracy?: number; f1_macro?: number; nota?: string; origen?: string };
type ReporteCnn = Reporte & {
  accuracy_entrenamiento?: number;
  ejemplos_entrenamiento?: number;
  ejemplos_prueba?: number;
  ejemplos?: string[];
};

export function ModelosExtra() {
  const [red, setRed] = useState<Reporte | null>(null);
  const [cnn, setCnn] = useState<ReporteCnn | null>(null);
  const [rnn, setRnn] = useState<Reporte | null>(null);
  const [avisos, setAvisos] = useState<string[]>([]);
  const [archivo, setArchivo] = useState("cpu/01.jpg");
  const [resultadoFoto, setResultadoFoto] = useState("");

  useEffect(() => {
    const pendientes: Promise<void>[] = [
      api<Reporte>("/api/v1/ai/neural").then((respuesta) => setRed(respuesta.datos)).catch((motivo: Error) => setAvisos((actual) => [...actual, motivo.message])),
      api<ReporteCnn>("/api/v1/ai/cnn").then((respuesta) => setCnn(respuesta.datos)).catch((motivo: Error) => setAvisos((actual) => [...actual, motivo.message])),
      api<Reporte>("/api/v1/ai/rnn").then((respuesta) => setRnn(respuesta.datos)).catch((motivo: Error) => setAvisos((actual) => [...actual, motivo.message])),
    ];
    void Promise.all(pendientes);
  }, []);

  async function clasificar(cuerpo: { ejemplo?: string; imagen_base64?: string }, etiqueta: string) {
    setResultadoFoto("");
    try {
      const respuesta = await api<{ clase_predicha: string; nota: string; archivo?: string }>("/api/v1/ai/cnn/classify", {
        method: "POST",
        body: JSON.stringify(cuerpo),
      });
      const real = etiqueta.split("/")[0];
      const predicha = respuesta.datos.clase_predicha;
      const juicio = etiqueta.includes("/")
        ? predicha === real
          ? `Acertó: ${predicha}.`
          : `Dijo ${predicha}. La foto es ${real}.`
        : `Clasificó la foto como ${predicha}.`;
      setResultadoFoto(`${juicio} ${respuesta.datos.nota}`);
    } catch (motivo) {
      setResultadoFoto(motivo instanceof Error ? motivo.message : "No se pudo clasificar la fotografía.");
    }
  }

  function leerArchivo(evento: FormEvent) {
    evento.preventDefault();
    const entrada = (evento.currentTarget.elements.namedItem("foto") as HTMLInputElement).files?.[0];
    if (!entrada) {
      setResultadoFoto("Elige una fotografía.");
      return;
    }
    const lector = new FileReader();
    lector.onload = () => {
      const texto = String(lector.result ?? "");
      const contenido = texto.includes(",") ? texto.split(",")[1] : "";
      void clasificar({ imagen_base64: contenido }, entrada.name);
    };
    lector.readAsDataURL(entrada);
  }

  return (
    <section className="space-y-4">
      <h2 className="text-xl font-semibold">Otras redes</h2>
      {avisos.map((aviso) => (
        <p key={aviso} className="aviso aviso-error">
          {aviso}
        </p>
      ))}
      <article className="panel space-y-2 text-sm">
        <h3 className="font-medium">Red neuronal de intenciones</h3>
        <p>Accuracy {red ? `${((red.accuracy ?? 0) * 100).toFixed(1)} %` : "—"} · F1 macro {red ? `${((red.f1_macro ?? 0) * 100).toFixed(1)} %` : "—"}</p>
        <p className="muted">{red?.nota}</p>
      </article>
      <article className="panel space-y-2 text-sm">
        <h3 className="font-medium">Red recurrente sobre el texto</h3>
        <p>Accuracy {rnn ? `${((rnn.accuracy ?? 0) * 100).toFixed(1)} %` : "—"} · F1 macro {rnn ? `${((rnn.f1_macro ?? 0) * 100).toFixed(1)} %` : "—"}</p>
        <p className="muted">{rnn?.nota}</p>
      </article>
      <article className="panel space-y-3 text-sm">
        <h3 className="font-medium">CNN de fotografías de hardware</h3>
        <p>
          Prueba {cnn ? `${((cnn.accuracy ?? 0) * 100).toFixed(1)} %` : "—"} sobre {cnn?.ejemplos_prueba ?? "—"} fotos apartadas ·
          entrenamiento {cnn ? `${((cnn.accuracy_entrenamiento ?? 0) * 100).toFixed(1)} %` : "—"} sobre {cnn?.ejemplos_entrenamiento ?? "—"}
        </p>
        <p className="muted">{cnn?.nota}</p>
        <div className="flex flex-wrap gap-3">
          {(cnn?.ejemplos ?? ["cpu/01.jpg"]).map((ejemplo) => (
            <button key={ejemplo} className="space-y-1 text-left" type="button" onClick={() => { setArchivo(ejemplo); void clasificar({ ejemplo }, ejemplo); }}>
              <img alt={ejemplo} className="h-20 w-20 rounded object-cover" src={`${API_URL}/api/v1/ai/cnn/fotos/${ejemplo}`} />
              <span className="block text-xs">{ejemplo}</span>
            </button>
          ))}
        </div>
        <form className="flex flex-wrap items-end gap-3" onSubmit={leerArchivo}>
          <label htmlFor="foto" className="text-sm">
            Tu fotografía
            <input id="foto" name="foto" className="field mt-1" type="file" accept="image/jpeg,image/png,image/webp" />
          </label>
          <button className="btn" type="submit">
            Clasificar fotografía
          </button>
        </form>
        {resultadoFoto ? <p>{resultadoFoto}</p> : null}
        <p className="muted">Foto seleccionada: {archivo}</p>
      </article>
    </section>
  );
}

export function Ingreso() {
  const [usuario, setUsuario] = useState("estudiante");
  const [clave, setClave] = useState("");
  const [aviso, setAviso] = useState("");
  const [motor, setMotor] = useState("");

  useEffect(() => {
    api<{ motor: string; destino: string; aviso: string }>("/api/v1/persistence")
      .then((respuesta) => setMotor(`${respuesta.datos.motor}: ${respuesta.datos.destino}. ${respuesta.datos.aviso}`))
      .catch((motivo: Error) => setMotor(motivo.message));
  }, []);

  async function entrar(evento: FormEvent) {
    evento.preventDefault();
    setAviso("");
    try {
      const respuesta = await api<{ sesionId: string; nombre: string }>("/api/v1/auth/login", {
        method: "POST",
        body: JSON.stringify({ usuario, clave }),
      });
      guardarSesion(respuesta.datos.sesionId);
      setAviso(`${respuesta.mensaje} ${respuesta.datos.nombre}.`);
    } catch (motivo) {
      setAviso(motivo instanceof Error ? motivo.message : "No se pudo entrar.");
    }
  }

  return (
    <section className="panel space-y-3">
      <h2 className="font-medium">Sesión de demostración</h2>
      <p className="muted text-sm">Un usuario local, sin datos personales. La sesión anónima sigue funcionando si no entras.</p>
      <p className="text-sm">{motor}</p>
      <form className="grid gap-3 sm:grid-cols-2" onSubmit={entrar}>
        <label className="text-sm" htmlFor="usuario">
          Usuario
          <input id="usuario" className="field mt-1" value={usuario} onChange={(evento) => setUsuario(evento.target.value)} />
        </label>
        <label className="text-sm" htmlFor="clave">
          Clave
          <input id="clave" className="field mt-1" type="password" value={clave} onChange={(evento) => setClave(evento.target.value)} />
        </label>
        <button className="btn sm:col-span-2" type="submit">
          Entrar
        </button>
      </form>
      {aviso ? <p className="text-sm">{aviso}</p> : null}
    </section>
  );
}
