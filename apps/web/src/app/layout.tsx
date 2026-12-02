import type { Metadata } from "next";
import { Shell } from "@/components/shell";
import "./globals.css";

export const metadata: Metadata = {
  title: "EduSO AI",
  description: "Laboratorio inteligente de Sistemas Operativos",
};

const temaInicial = `(function(){try{var t=localStorage.getItem("eduso-tema");if(t!=="light"){document.documentElement.classList.add("dark");}}catch(e){}})();`;

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="es" className="dark" suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: temaInicial }} />
      </head>
      <body>
        <Shell>{children}</Shell>
      </body>
    </html>
  );
}
