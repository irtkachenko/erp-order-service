import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        surface: {
          DEFAULT: "#09090b",   // zinc-950 — основний фон
          raised: "#18181b",    // zinc-900 — карти, сайдбар
          overlay: "#27272a",   // zinc-800 — ховер, бордери
        },
        border: {
          DEFAULT: "#27272a",   // zinc-800
          light: "#e4e4e7",    // zinc-200 (light mode)
        },
        text: {
          primary: "#fafafa",   // zinc-50
          secondary: "#a1a1aa", // zinc-400
          muted: "#71717a",    // zinc-500
        },
        accent: {
          blue: "#3b82f6",
          emerald: "#10b981",
          red: "#ef4444",
        },
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
      },
      animation: {
        "fade-in": "fadeIn 0.2s ease-out",
        "slide-up": "slideUp 0.3s ease-out",
        "pulse-soft": "pulseSoft 2s ease-in-out infinite",
      },
      keyframes: {
        fadeIn: {
          "0%": { opacity: "0" },
          "100%": { opacity: "1" },
        },
        slideUp: {
          "0%": { opacity: "0", transform: "translateY(8px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
        pulseSoft: {
          "0%, 100%": { opacity: "1" },
          "50%": { opacity: "0.7" },
        },
      },
    },
  },
  plugins: [],
};
export default config;