/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        atira: {
          navy: '#1B3A5C',
          blue: '#2E75B6',
        },
      },
    },
  },
  plugins: [],
}
