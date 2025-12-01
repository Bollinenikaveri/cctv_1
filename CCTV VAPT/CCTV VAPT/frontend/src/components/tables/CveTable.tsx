type CveRecord = {
  cve_id: string;
  description?: string;
  cvss_score?: number;
  severity?: string;
  vector?: string;
};

type Props = {
  items: CveRecord[];
};

const severityColor = (severity?: string) => {
  switch (severity?.toLowerCase()) {
    case "critical":
      return "text-rose-400";
    case "high":
      return "text-orange-400";
    case "medium":
      return "text-amber-400";
    default:
      return "text-slate-400";
  }
};

export default function CveTable({ items = [] }: Props) {
  return (
    <div className="bg-slate-900/70 border border-slate-800 rounded-xl p-4">
      <div className="flex items-center justify-between mb-3">
        <div>
          <h3 className="text-lg font-semibold">Recent CVE Intelligence</h3>
          <p className="text-sm text-slate-500">Automatically ingested from NVD feed.</p>
        </div>
      </div>
      <div className="overflow-x-auto">
        <table className="min-w-full text-sm">
          <thead className="text-slate-400">
            <tr>
              <th className="text-left py-2">CVE</th>
              <th>Description</th>
              <th>CVSS</th>
              <th>Vector</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800">
            {items.map((cve) => (
              <tr key={cve.cve_id}>
                <td className="py-2 font-semibold text-emerald-300">{cve.cve_id}</td>
                <td className="text-slate-300">{cve.description}</td>
                <td className={`font-semibold ${severityColor(cve.severity)}`}>
                  {cve.cvss_score ?? "n/a"} ({cve.severity ?? "n/a"})
                </td>
                <td className="text-xs text-slate-500">{cve.vector ?? "n/a"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}



