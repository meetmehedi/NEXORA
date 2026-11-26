/** @type {import('tailwindcss').Config} */
module.exports = {
  darkMode: "class",
  content: [
    "./templates/**/*.html",
    "./apps/**/*.py",
    "./static/js/**/*.js",
  ],
  theme: {
    extend: {
      fontFamily: {
        display: ['"Space Grotesk"', "system-ui", "sans-serif"],
        sans: ['"Plus Jakarta Sans"', "system-ui", "sans-serif"],
        mono: ['"JetBrains Mono"', "ui-monospace", "monospace"],
      },
      colors: {
        canvas: {
          dark: "#070913",
          light: "#F8FAFC",
        },
        surface: {
          dark: "#0E1325",
          light: "#FFFFFF",
        },
        elevated: {
          dark: "#151C36",
          light: "#F1F5F9",
        },
        aura: {
          indigo: "#6366F1",
          deep: "#4338CA",
          electric: "#38BDF8",
          warm: "#F59E0B",
        },
      },
      boxShadow: {
        aura: "0 0 60px -15px rgba(99, 102, 241, 0.35), 0 0 30px -10px rgba(56, 189, 248, 0.2)",
        card: "0 10px 35px -15px rgba(2, 6, 23, 0.45)",
      },
    },
  },
  plugins: [
    require("@tailwindcss/typography"),
    require("@tailwindcss/forms"),
  ],
};
