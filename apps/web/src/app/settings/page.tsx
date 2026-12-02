"use client";

import { Ingreso } from "@/components/modelos-extra";

export default function Ajustes() {
  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-semibold">Ajustes</h1>
        <p className="muted mt-2">La demostración puede seguir anónima. El ingreso solo abre el perfil local de práctica.</p>
      </div>
      <Ingreso />
      <section className="panel space-y-2 text-sm">
        <p>El tema claro u oscuro se cambia con el botón del encabezado y se recuerda en este navegador.</p>
        <p>La API esperada es {process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000"}.</p>
        <p>El progreso de misiones se guarda en SQLite, o en MySQL si el servidor está configurado. No usa PostgreSQL.</p>
        <p>Los simuladores y la terminal no ejecutan comandos en el sistema anfitrión.</p>
      </section>
    </div>
  );
}
