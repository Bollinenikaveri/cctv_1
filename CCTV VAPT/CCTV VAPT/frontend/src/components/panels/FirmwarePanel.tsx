type Props = {
  data?: {
    version: string;
    patch_available: boolean;
    recommended: string;
  };
  cves?: any[];
};

export default function FirmwarePanel({ data, cves = [] }: Props) {
  // Default firmware data if undefined
  const firmwareData = data || {
    version: "Unknown",
    patch_available: false,
    recommended: "N/A",
  };

  return (
    <div className="bg-slate-900/70 border border-slate-800 rounded-xl p-4">
      <div className="flex justify-between items-center mb-3">
        <div>
          <h3 className="font-semibold">Firmware & CVE Intelligence</h3>
          <p className="text-sm text-slate-500">Version tracking and patch guidance</p>
        </div>
        {firmwareData.patch_available && (
          <span className="text-xs px-2 py-1 rounded-full bg-rose-500/10 text-rose-300 uppercase">
            Patch Available
          </span>
        )}
      </div>
      <div className="grid sm:grid-cols-2 gap-4 text-sm">
        <div className="bg-slate-950/60 p-3 rounded-lg border border-slate-800">
          <p className="text-slate-400">Current Version</p>
          <p className="text-lg font-semibold">{firmwareData.version}</p>
        </div>
        <div className="bg-slate-950/60 p-3 rounded-lg border border-slate-800">
          <p className="text-slate-400">Recommended</p>
          <p className="text-lg font-semibold">{firmwareData.recommended}</p>
        </div>
      </div>
      <div className="mt-4">
        <h4 className="font-semibold text-sm text-slate-400 mb-2">Matched CVEs</h4>
        <div className="space-y-2">
          {cves.length > 0 ? (
            cves.map((cve, index) => (
              <div
                key={cve?.cve_id || `cve-${index}`}
                className="border border-slate-800 rounded-lg p-3 text-sm bg-slate-950/70"
              >
                <p className="font-semibold">
                  {cve?.cve_id || "Unknown CVE"} · CVSS {cve?.cvss_score || "N/A"}
                </p>
                <p className="text-slate-400">{cve?.description || "No description available"}</p>
                {cve?.patch && (
                  <p className="text-xs text-emerald-300 mt-1">Patch: {cve.patch}</p>
                )}
              </div>
            ))
          ) : (
            <p className="text-sm text-slate-500 italic">No CVEs matched</p>
          )}
        </div>
      </div>
    </div>
  );
}




