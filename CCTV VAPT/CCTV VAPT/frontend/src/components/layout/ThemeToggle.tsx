import { toggleTheme } from "../../hooks/useTheme";

export default function ThemeToggle() {
  return (
    <button
      onClick={toggleTheme}
      className="p-2 rounded-lg border border-slate-800 hover:bg-slate-800 transition"
      aria-label="Toggle theme"
    >
      <svg viewBox="0 0 24 24" className="w-5 h-5" fill="none" stroke="currentColor">
        <path
          d="M12 3a9 9 0 0 0 0 18 9 9 0 0 1 0-18z"
          strokeWidth="1.5"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
      </svg>
    </button>
  );
}



