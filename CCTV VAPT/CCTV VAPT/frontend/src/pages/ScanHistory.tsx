import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { fetchScanStatuses, fetchActiveScanCount } from "../services/api";
import ScanStatusPanel from "../components/panels/ScanStatusPanel";

export default function ScanHistory() {
  const [selectedScanId, setSelectedScanId] = useState<string | null>(null);

  const { data: activeCountData } = useQuery({
    queryKey: ["activeScanCount"],
    queryFn: fetchActiveScanCount,
    refetchInterval: 5000, // Refresh every 5 seconds
  });

  const { data: scanStatusesData, refetch } = useQuery({
    queryKey: ["scanStatuses"],
    queryFn: () => fetchScanStatuses(undefined, 50),
    refetchInterval: 10000, // Refresh every 10 seconds
  });

  const activeScans = scanStatusesData?.statuses?.filter(
    (s: any) => s.status === "running" || s.status === "queued"
  ) || [];

  const completedScans = scanStatusesData?.statuses?.filter(
    (s: any) => s.status === "completed" || s.status === "failed" || s.status === "cancelled"
  ) || [];

  const getStatusBadge = (status: string) => {
    const badges: Record<string, string> = {
      queued: "bg-yellow-900/30 text-yellow-400",
      running: "bg-blue-900/30 text-blue-400",
      completed: "bg-green-900/30 text-green-400",
      failed: "bg-red-900/30 text-red-400",
      cancelled: "bg-gray-900/30 text-gray-400",
    };
    return badges[status] || badges.queued;
  };

  const formatDuration = (started: string, completed?: string) => {
    if (!started) return "N/A";
    const start = new Date(started);
    const end = completed ? new Date(completed) : new Date();
    const diffMs = end.getTime() - start.getTime();
    const diffMins = Math.floor(diffMs / 60000);
    const diffSecs = Math.floor((diffMs % 60000) / 1000);
    return `${diffMins}m ${diffSecs}s`;
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold">Scan History & Status</h1>
        <p className="text-slate-400 text-sm">
          Monitor active scans in real-time and review past scan results
        </p>
      </div>

      {/* Active Scans Count */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="bg-slate-900/70 border border-slate-800 rounded-xl p-4">
          <h3 className="text-sm text-slate-400 mb-1">Active Scans</h3>
          <p className="text-3xl font-bold text-blue-400">
            {activeCountData?.active_scans || 0}
          </p>
        </div>
        <div className="bg-slate-900/70 border border-slate-800 rounded-xl p-4">
          <h3 className="text-sm text-slate-400 mb-1">Total Scans</h3>
          <p className="text-3xl font-bold">{scanStatusesData?.count || 0}</p>
        </div>
        <div className="bg-slate-900/70 border border-slate-800 rounded-xl p-4">
          <h3 className="text-sm text-slate-400 mb-1">Completed Today</h3>
          <p className="text-3xl font-bold text-green-400">
            {completedScans.filter((s: any) => {
              const completedDate = new Date(s.completed_at);
              const today = new Date();
              return completedDate.toDateString() === today.toDateString();
            }).length}
          </p>
        </div>
      </div>

      {/* Active Scans with Real-time Status */}
      {activeScans.length > 0 && (
        <div className="space-y-4">
          <h2 className="text-xl font-semibold flex items-center gap-2">
            <span className="animate-pulse text-blue-400">●</span>
            Active Scans
          </h2>
          {activeScans.map((scan: any) => (
            <ScanStatusPanel
              key={scan.scan_id}
              scanId={scan.scan_id}
              onComplete={() => refetch()}
            />
          ))}
        </div>
      )}

      {/* Scan History */}
      <div className="bg-slate-900/70 border border-slate-800 rounded-xl p-4">
        <h2 className="text-lg font-semibold mb-4">Scan History</h2>

        {completedScans.length === 0 ? (
          <div className="text-center py-8 text-slate-400">
            No completed scans yet
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="border-b border-slate-700">
                <tr className="text-left">
                  <th className="pb-3 font-semibold">Scan ID</th>
                  <th className="pb-3 font-semibold">Status</th>
                  <th className="pb-3 font-semibold">Type</th>
                  <th className="pb-3 font-semibold">Devices</th>
                  <th className="pb-3 font-semibold">Vulnerabilities</th>
                  <th className="pb-3 font-semibold">Duration</th>
                  <th className="pb-3 font-semibold">Started</th>
                  <th className="pb-3 font-semibold">Actions</th>
                </tr>
              </thead>
              <tbody>
                {completedScans.map((scan: any) => (
                  <tr key={scan.scan_id} className="border-b border-slate-800">
                    <td className="py-3 font-mono text-xs">{scan.scan_id}</td>
                    <td className="py-3">
                      <span
                        className={`px-2 py-1 rounded text-xs font-semibold ${getStatusBadge(
                          scan.status
                        )}`}
                      >
                        {scan.status}
                      </span>
                    </td>
                    <td className="py-3 capitalize">{scan.scan_type}</td>
                    <td className="py-3">
                      {scan.devices_scanned} / {scan.total_devices}
                    </td>
                    <td className="py-3">
                      <span className="text-orange-400">
                        {scan.vulnerabilities_found || 0}
                      </span>
                      {scan.critical_findings > 0 && (
                        <span className="ml-2 text-red-400">
                          ({scan.critical_findings} critical)
                        </span>
                      )}
                    </td>
                    <td className="py-3">
                      {formatDuration(scan.started_at, scan.completed_at)}
                    </td>
                    <td className="py-3">
                      {new Date(scan.queued_at).toLocaleString()}
                    </td>
                    <td className="py-3">
                      <button
                        onClick={() => setSelectedScanId(scan.scan_id)}
                        className="text-blue-400 hover:text-blue-300 text-xs"
                      >
                        View Details
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Scan Details Modal */}
      {selectedScanId && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
          <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 max-w-4xl w-full max-h-[90vh] overflow-y-auto">
            <div className="flex justify-between items-center mb-4">
              <h2 className="text-2xl font-bold">Scan Details</h2>
              <button
                onClick={() => setSelectedScanId(null)}
                className="text-slate-400 hover:text-white"
              >
                ✕
              </button>
            </div>
            <ScanStatusPanel scanId={selectedScanId} />
          </div>
        </div>
      )}
    </div>
  );
}
