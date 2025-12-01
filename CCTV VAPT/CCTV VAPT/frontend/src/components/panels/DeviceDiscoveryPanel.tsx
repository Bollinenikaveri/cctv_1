import { useNavigate, Link } from "react-router-dom";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import StatusBadge from "../common/StatusBadge";
import { runFullScan } from "../../services/api";
import { useState } from "react";
import type { ChangeEvent } from "react";

type Device = {
  _id: string;
  vendor?: string;
  model?: string;
  ip: string;
  port: number;
  firmware_version?: string;
  status: string;
  geo?: { city?: string; country?: string };
};

type Props = {
  devices: Device[];
};

export default function DeviceDiscoveryPanel({ devices = [] }: Props) {
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [search, setSearch] = useState("");

  const scanMutation = useMutation({
    mutationFn: (deviceId: string) => runFullScan(deviceId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["devices"] });
      queryClient.invalidateQueries({ queryKey: ["summary"] });
      queryClient.invalidateQueries({ queryKey: ["scan-history"] });
    },
  });

  const handleRunScan = (e: React.MouseEvent, deviceId: string) => {
    e.stopPropagation();
    scanMutation.mutate(deviceId);
  };

  const handleSearchChange = (e: ChangeEvent<HTMLInputElement>) => {
    setSearch(e.target.value);
  };

  // Filter devices based on search term (IP, vendor, model)
  const filteredDevices = devices.filter((device) => {
    const term = search.toLowerCase();
    return (
      device.ip.includes(term) ||
      (device.vendor && device.vendor.toLowerCase().includes(term)) ||
      (device.model && device.model.toLowerCase().includes(term))
    );
  });

  return (
    <div className="bg-slate-900/70 border border-slate-800 rounded-xl p-4">
      <div className="flex justify-between mb-3">
        <div>
          <h3 className="text-lg font-semibold">Device Discovery</h3>
          <p className="text-sm text-slate-500">Discovered CCTV cameras and DVRs</p>
        </div>
        <input
          type="search"
          placeholder="Search IP / vendor"
          className="bg-slate-800 px-3 py-2 rounded-lg text-sm border border-slate-700"
          value={search}
          onChange={handleSearchChange}
        />
      </div>
      <div className="overflow-x-auto">
        <table className="min-w-full text-sm">
          <thead className="text-slate-400">
            <tr>
              <th className="text-left py-2">Device</th>
              <th>Firmware</th>
              <th>Status</th>
              <th>Geo</th>
              <th className="text-right">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800">
            {filteredDevices.slice(0, 10).map((device) => (
              <tr
                key={device._id}
                className="hover:bg-slate-800/30 cursor-pointer"
                onClick={() => device._id && navigate(`/devices/${device._id}`)}
              >
                <td className="py-2">
                  <Link to={`/devices/${device._id}`} className="font-semibold hover:text-emerald-300 transition">
                    {(device.vendor || "Unknown")} {(device.model || "")}
                  </Link>
                  <p className="text-xs text-slate-500">{device.ip}:{device.port}</p>
                </td>
                <td>{device.firmware_version}</td>
                <td><StatusBadge status={device.status} /></td>
                <td className="text-xs text-slate-500">
                  {device.geo?.city}, {device.geo?.country}
                </td>
                <td className="text-right">
                  <button
                    onClick={(e) => handleRunScan(e, device._id)}
                    className="px-3 py-1 text-xs bg-emerald-500/20 border border-emerald-500/40 rounded-lg text-emerald-100 disabled:opacity-50"
                    disabled={scanMutation.isPending}
                  >
                    {scanMutation.isPending ? "Scanning..." : "Run Scan"}
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

