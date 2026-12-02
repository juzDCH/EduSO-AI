export const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000";

export type Sobre<T> = {
  ok: boolean;
  mensaje: string;
  datos: T;
};

export function sessionId(): string {
  const clave = "eduso-sesion";
  const actual = localStorage.getItem(clave);
  if (actual && /^[A-Za-z0-9-]{8,64}$/.test(actual)) {
    return actual;
  }
  const nuevo = crypto.randomUUID();
  localStorage.setItem(clave, nuevo);
  return nuevo;
}

export function guardarSesion(identificador: string) {
  localStorage.setItem("eduso-sesion", identificador);
}

function detalle(cuerpo: { detail?: unknown }): string {
  if (typeof cuerpo.detail === "string" && cuerpo.detail) {
    return cuerpo.detail;
  }
  return "La solicitud no se pudo completar.";
}

export async function api<T>(ruta: string, init?: RequestInit): Promise<Sobre<T>> {
  const headers = new Headers(init?.headers);
  if (init?.body) {
    headers.set("Content-Type", "application/json");
  }
  headers.set("X-Session-Id", sessionId());

  let respuesta: Response;
  try {
    respuesta = await fetch(`${API_URL}${ruta}`, { ...init, headers, cache: "no-store" });
  } catch {
    throw new Error("No se pudo conectar con el backend. Comprueba que la API esté en marcha.");
  }

  const cuerpo = (await respuesta.json().catch(() => ({}))) as Sobre<T> & { detail?: unknown };
  if (!respuesta.ok) {
    throw new Error(detalle(cuerpo));
  }
  return cuerpo;
}
