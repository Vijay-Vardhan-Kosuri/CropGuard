/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        forest: {
          50: "#F2F7F2",
          100: "#DFECE0",
          600: "#2F6B3B",
          700: "#25572F",
          800: "#1C4224",
          900: "#132D19",
        },
        olive: {
          100: "#EEF0E4",
          600: "#6B7B42",
          700: "#546133",
        },
        soil: {
          50: "#FAF8F3",
          100: "#F2EDE1",
          200: "#E4DCCB",
          700: "#6B5742",
        },
      },
    },
  },
  plugins: [],
};
