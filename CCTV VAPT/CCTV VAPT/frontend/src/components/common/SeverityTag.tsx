type Props = {
  level: "Low" | "Medium" | "High" | "Critical" | string;
};

const classes: Record<string, string> = {
  Low: "bg-slate-700 text-slate-200",
  Medium: "bg-amber-500/20 text-amber-300",
  High: "bg-orange-500/20 text-orange-300",
  Critical: "bg-rose-500/20 text-rose-300",
};

export default function SeverityTag({ level }: Props) {
  return (
    <span className={`px-2 py-1 rounded text-xs font-semibold ${classes[level] ?? "bg-slate-700"}`}>
      {level}
    </span>
  );
}



