type Props = {
  title: string;
  value: string | number;
  change?: string;
  severity?: "low" | "medium" | "high" | "critical";
};

const palette: Record<string, string> = {
  low: "text-emerald-300",
  medium: "text-amber-300",
  high: "text-orange-300",
  critical: "text-rose-300",
};

export default function MetricCard({ title, value, change, severity = "low" }: Props) {
  return (
    <div className="bg-slate-900/70 border border-slate-800 rounded-xl p-4 shadow-inner">
      <p className="text-xs uppercase tracking-widest text-slate-500">{title}</p>
      <div className="flex items-end justify-between mt-2">
        <span className={`text-3xl font-semibold ${palette[severity]}`}>{value}</span>
        {change && <span className="text-xs text-slate-500">{change}</span>}
      </div>
    </div>
  );
}



