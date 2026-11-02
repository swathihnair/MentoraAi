/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Comic book palette
        'paper': '#FAF8F5',
        'paper-dark': '#F5F2ED',
        'ink': '#1A1A1A',
        'ink-light': '#3A3A3A',
        'cobalt': '#2B5BA6',
        'cobalt-light': '#3D7BC9',
        'tomato': '#E74C3C',
        'tomato-light': '#FF6B5B',
        'mustard': '#F9B233',
        'mustard-light': '#FFC556',
        'teal': '#16A085',
        'teal-light': '#1ABC9C',
      },
      fontFamily: {
        'comic': ['"Bangers"', '"Comic Sans MS"', 'cursive'],
        'sans': ['Inter', 'system-ui', 'sans-serif'],
      },
      boxShadow: {
        'comic': '4px 4px 0px 0px rgba(26, 26, 26, 1)',
        'comic-sm': '2px 2px 0px 0px rgba(26, 26, 26, 1)',
        'comic-lg': '6px 6px 0px 0px rgba(26, 26, 26, 1)',
      },
      borderWidth: {
        '3': '3px',
      },
    },
  },
  plugins: [],
}
