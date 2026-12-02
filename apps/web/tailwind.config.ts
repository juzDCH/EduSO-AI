import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: "class",
  content: ["./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#0B1120",
        panel: "#111827",
        primary: "#2563EB",
        accent: "#06B6D4",
      },
    },
  },
  plugins: [],
};

export default config;
