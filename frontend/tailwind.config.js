/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{vue,js,ts,jsx,tsx}",
    "./node_modules/frappe-ui/src/components/**/*.{vue,js,ts}",
  ],
  theme: {
    extend: {
      colors: {
        brand: {
          50: "#fef7ee",
          100: "#fdedd3",
          200: "#fad6a5",
          300: "#f6b96d",
          400: "#f19332",
          500: "#ee7a12",
          600: "#df6108",
          700: "#b94909",
          800: "#933a0e",
          900: "#77310f",
        },
      },
    },
  },
  plugins: [],
};
