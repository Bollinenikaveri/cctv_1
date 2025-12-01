type ScanRecord = {
  _id?: string;
  device_id: string;
  ip?: string;
  vendor?: string;
  model?: string;
  run_at: string;
  risk?: { tier: string; risk: number };
  vulnerabilities?: any[];
};

type Props = {
  items: ScanRecord[];
};

const severityBadge = (tier?: string) => {
  switch (tier) {
    case "critical":
      return "bg-rose-500/10 text-rose-300";
    case "high":
      return "bg-orange-500/10 text-orange-300";
    case "medium":
      return "bg-amber-500/10 text-amber-300";
    default:
      return "bg-slate-700 text-slate-200";
  }
};

export default function ScanHistoryTable({ items = [] }: Props) {
  return (
    <div className="bg-slate-900/70 border border-slate-800 rounded-xl p-4">
      <div className="flex items-center justify-between mb-3">
        <h3 className="text-lg font-semibold">Scan History</h3>
        <span className="text-xs text-slate-500">{items.length} records</span>
      </div>
      <div className="overflow-x-auto">
        <table className="min-w-full text-sm">
          <thead className="text-slate-400">
            <tr>
              <th className="text-left py-2">Device</th>
              <th>Run At</th>
              <th>Risk</th>
              <th>Findings</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800">
            {items.map((scan) => (
              <tr key={scan._id ?? scan.run_at}>
                <td className="py-2">
                  <p className="font-semibold">{scan.vendor ?? "Device"} {scan.model ?? ""}</p>
                  <p className="text-xs text-slate-400">{scan.ip ?? ""} · ID {scan.device_id}</p>
                </td>
                <td>{new Date(scan.run_at).toLocaleString()}</td>
                <td>
                  <span className={`px-2 py-1 rounded-full text-xs ${severityBadge(scan.risk?.tier)}`}>
                    {scan.risk?.tier ?? "n/a"} · {scan.risk?.risk ?? "--"}
                  </span>
                </td>
                <td>{scan.vulnerabilities?.length ?? 0} Findings</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}



