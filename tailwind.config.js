/** @type {import('tailwindcss').Config} */
module.exports = {
  // Scan Python too: class strings also live in code (e.g. badge_classes
  // in scoring/engine.py). Tailwind does a plain text scan, so literal
  // class names in .py files are picked up, but computed ones are not.
  content: ["./src/**/*.html", "./src/**/*.py"],
  theme: {
    extend: {},
  },
  plugins: [],
};
