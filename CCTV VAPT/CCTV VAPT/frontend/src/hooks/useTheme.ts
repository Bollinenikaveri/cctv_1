import { useEffect } from "react";

const THEME_KEY = "cctv-theme";

export default function useTheme() {
  useEffect(() => {
    const preferred = localStorage.getItem(THEME_KEY) || "dark";
    document.documentElement.classList.add(preferred);
  }, []);
}

export function toggleTheme() {
  const current = document.documentElement.classList.contains("dark")
    ? "dark"
    : "light";
  const next = current === "dark" ? "light" : "dark";
  document.documentElement.classList.remove(current);
  document.documentElement.classList.add(next);
  localStorage.setItem(THEME_KEY, next);
}



