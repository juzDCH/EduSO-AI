"use client";

import {
  Award,
  BarChart3,
  BookOpen,
  Brain,
  Cpu,
  Flag,
  LayoutDashboard,
  MemoryStick,
  MessageSquare,
  Moon,
  Sun,
  Settings,
  TerminalSquare,
} from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";

const ENLACES = [
  { href: "/", etiqueta: "Inicio", icono: LayoutDashboard },
  { href: "/learning", etiqueta: "Centro de aprendizaje", icono: BookOpen },
  { href: "/tutor", etiqueta: "Tutor IA", icono: MessageSquare },
  { href: "/missions", etiqueta: "Misiones", icono: Flag },
  { href: "/lab", etiqueta: "Laboratorio", icono: Cpu },
  { href: "/lab/architecture", etiqueta: "Arquitectura", icono: Cpu },
  { href: "/missions/system-recovery", etiqueta: "Recuperación", icono: Flag },
  { href: "/lab/cpu", etiqueta: "Planificación", icono: Cpu },
  { href: "/lab/processes", etiqueta: "Procesos", icono: Cpu },
  { href: "/lab/memory", etiqueta: "Memoria", icono: MemoryStick },
  { href: "/lab/terminal", etiqueta: "Terminal", icono: TerminalSquare },
  { href: "/assessments", etiqueta: "Retos", icono: Brain },
  { href: "/achievements", etiqueta: "Logros", icono: Award },
  { href: "/analytics/learning", etiqueta: "Analítica", icono: BarChart3 },
  { href: "/analytics/ai", etiqueta: "Modelo de IA", icono: Brain },
  { href: "/settings", etiqueta: "Ajustes", icono: Settings },
];

function activo(ruta: string, href: string) {
  if (href === "/missions" || href === "/lab") {
    return ruta === href;
  }
  return ruta === href || ruta.startsWith(`${href}/`);
}

export function Shell({ children }: { children: React.ReactNode }) {
  const ruta = usePathname();
  const [claro, setClaro] = useState(false);

  useEffect(() => {
    setClaro(document.documentElement.classList.contains("light"));
  }, []);

  function alternarTema() {
    const siguiente = !claro;
    document.documentElement.classList.toggle("dark", !siguiente);
    document.documentElement.classList.toggle("light", siguiente);
    localStorage.setItem("eduso-tema", siguiente ? "light" : "dark");
    setClaro(siguiente);
  }

  return (
    <div className="min-h-screen md:grid md:grid-cols-[240px_1fr]">
      <aside className="border-b border-slate-200 bg-white dark:border-slate-800 dark:bg-panel md:border-b-0 md:border-r">
        <div className="px-5 py-5">
          <p className="text-xs font-semibold uppercase tracking-[0.18em] text-primary">EduSO AI</p>
          <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">Intelligent Operating System Lab</p>
        </div>
        <nav className="flex gap-1 overflow-x-auto px-3 pb-3 md:block md:space-y-1 md:px-3" aria-label="Principal">
          {ENLACES.map((enlace) => {
            const Icono = enlace.icono;
            const seleccionado = activo(ruta, enlace.href);
            return (
              <Link
                key={enlace.href}
                href={enlace.href}
                className={`flex shrink-0 items-center gap-2 rounded-lg px-3 py-2 text-sm ${
                  seleccionado
                    ? "bg-blue-50 font-medium text-primary dark:bg-slate-800"
                    : "text-slate-600 hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-slate-800"
                }`}
                aria-current={seleccionado ? "page" : undefined}
              >
                <Icono size={16} aria-hidden="true" />
                {enlace.etiqueta}
              </Link>
            );
          })}
        </nav>
      </aside>
      <div>
        <header className="flex items-center justify-between border-b border-slate-200 px-5 py-4 dark:border-slate-800">
          <p className="text-sm text-slate-500 dark:text-slate-400">Learn. Interact. Build. Master.</p>
          <button type="button" className="btn-ghost" onClick={alternarTema}>
            {claro ? <Moon size={16} aria-hidden="true" /> : <Sun size={16} aria-hidden="true" />}
            <span className="ml-2">{claro ? "Oscuro" : "Claro"}</span>
          </button>
        </header>
        <main className="mx-auto max-w-5xl px-5 py-6">{children}</main>
      </div>
    </div>
  );
}
