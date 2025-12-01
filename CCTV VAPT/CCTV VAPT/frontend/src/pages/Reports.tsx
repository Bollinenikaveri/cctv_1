import DataExportButtons from "../components/common/DataExportButtons";

export default function Reports() {
  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-semibold">Reporting Center</h2>
          <p className="text-slate-500 text-sm">Download comprehensive VAPT reports in multiple formats</p>
        </div>
      </div>

      {/* Download Section */}
      <div className="bg-slate-900/70 border border-slate-800 rounded-xl p-8">
        <div className="max-w-2xl mx-auto text-center space-y-6">
          <div>
            <h3 className="text-xl font-semibold text-white mb-2">Export Scan Results</h3>
            <p className="text-slate-400 text-sm">
              Generate professional reports with complete vulnerability assessments, CVE intelligence, and compliance artifacts
            </p>
          </div>

          <div className="flex justify-center">
            <DataExportButtons />
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-left mt-8">
            <div className="bg-slate-800/50 border border-slate-700 rounded-lg p-4">
              <h4 className="text-sm font-semibold text-emerald-400 mb-2">PDF Report</h4>
              <p className="text-xs text-slate-400">
                Executive summary with charts, vulnerability details, and recommendations
              </p>
            </div>
            <div className="bg-slate-800/50 border border-slate-700 rounded-lg p-4">
              <h4 className="text-sm font-semibold text-blue-400 mb-2">CSV/JSON Export</h4>
              <p className="text-xs text-slate-400">
                Raw data export for analysis, integration with SIEM tools, and custom processing
              </p>
            </div>
          </div>

          <div className="text-xs text-slate-500 mt-6">
            <p>Reports include: Device inventory, vulnerability assessments, ML risk predictions, and remediation guidance</p>
          </div>
        </div>
      </div>

      {/* Recent Reports Section (Optional) */}
      <div className="bg-slate-900/50 border border-slate-800 rounded-xl p-4">
        <h3 className="text-sm font-semibold text-slate-300 mb-3">Recent Reports</h3>
        <p className="text-xs text-slate-400">
          Your recently generated reports will appear here. Use the export buttons above to create a new report.
        </p>
      </div>
    </div>
  );
}


