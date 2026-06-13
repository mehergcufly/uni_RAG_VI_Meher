/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./src/**/*.{js,jsx,ts,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        display: ["'Sora'", "sans-serif"],
        body:    ["'Nunito'", "sans-serif"],
        mono:    ["'JetBrains Mono'", "monospace"],
      },
      colors: {
        brand: {
          50:  "#eef5ff",
          100: "#d9e9ff",
          200: "#bcd6ff",
          300: "#8ebcff",
          400: "#5896fa",
          500: "#3373f5",
          600: "#1d52ea",
          700: "#1640d7",
          800: "#1835ae",
          900: "#1a3189",
        },
      },
      keyframes: {
        fadeUp: {
          "0%":   { opacity: 0, transform: "translateY(14px)" },
          "100%": { opacity: 1, transform: "translateY(0)" },
        },
        bounce3: {
          "0%, 60%, 100%": { transform: "translateY(0)" },
          "30%":           { transform: "translateY(-6px)" },
        },
        shimmer: {
          "0%":   { backgroundPosition: "-200% center" },
          "100%": { backgroundPosition:  "200% center" },
        },
      },
      animation: {
        fadeUp:   "fadeUp 0.35s ease forwards",
        bounce3:  "bounce3 1.1s infinite",
        shimmer:  "shimmer 2s linear infinite",
      },
    },
  },
  plugins: [],
};
