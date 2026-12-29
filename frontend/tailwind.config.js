/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
        display: ["Plus Jakarta Sans", "Inter", "system-ui", "sans-serif"],
      },
      colors: {
        jal: {
          950: "#072A3A",
          900: "#0B4F6C",
          800: "#0C5F80",
          700: "#0E7490",
          600: "#0891B2",
          100: "#E0F2FE",
          50: "#F0F9FF",
        },
      },
    },
  },
  plugins: [],
};
