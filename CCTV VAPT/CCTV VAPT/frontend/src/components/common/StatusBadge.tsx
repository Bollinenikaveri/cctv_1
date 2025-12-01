type Props = {
  status: "online" | "offline" | "vulnerable" | "secure" | string;
};

const colors: Record<string, string> = {
  online: "bg-emerald-500/20 text-emerald-300",
  secure: "bg-emerald-500/20 text-emerald-300",
  offline: "bg-slate-700 text-slate-300",
  vulnerable: "bg-rose-500/20 text-rose-300",
};

export default function StatusBadge({ status }: Props) {
  return (
    <span className={`text-xs px-2 py-1 rounded-full uppercase ${colors[status] ?? "bg-slate-800"}`}>
      {status}
    </span>
  );
}



