// Corail nuit — apparence : 7 couleurs d'accent, mode sombre / clair / auto.
// Le choix est gardé dans le navigateur (localStorage) et appliqué avant l'affichage
// (petit script dans index.html, même logique) pour éviter le flash au chargement.
const MODE_KEY = "onde.mode";
const ACCENT_KEY = "onde.accent";

export const ACCENTS = [
  ["corail", "Corail"], ["lagon", "Lagon"], ["lavande", "Lavande"], ["ambre", "Ambre"],
  ["sakura", "Sakura"], ["ocean", "Océan"], ["sauge", "Sauge"],
];

export const ACCENT_HEX = {
  corail: "#ff7a6e", lagon: "#37c7d6", lavande: "#a48bff", ambre: "#ffb454",
  sakura: "#ff9ec4", ocean: "#4f8dff", sauge: "#8fcfa0",
};

const media = matchMedia("(prefers-color-scheme: light)");

export function applyTheme() {
  const root = document.documentElement;
  const accent = localStorage.getItem(ACCENT_KEY) || "corail";
  const mode = localStorage.getItem(MODE_KEY) || "auto";
  root.dataset.accent = ACCENT_HEX[accent] ? accent : "corail";
  root.dataset.mode = mode === "auto" ? (media.matches ? "light" : "dark") : mode;
  let meta = document.querySelector('meta[name="theme-color"]');
  if (meta) meta.setAttribute("content", root.dataset.mode === "light" ? "#f7f2e9" : "#08080b");
}

export function mode() {
  return localStorage.getItem(MODE_KEY) || "auto";
}

export function accent() {
  return localStorage.getItem(ACCENT_KEY) || "corail";
}

export function setMode(value) {
  localStorage.setItem(MODE_KEY, value);
  applyTheme();
}

export function setAccent(value) {
  localStorage.setItem(ACCENT_KEY, value);
  applyTheme();
}

media.addEventListener("change", () => { if (mode() === "auto") applyTheme(); });
