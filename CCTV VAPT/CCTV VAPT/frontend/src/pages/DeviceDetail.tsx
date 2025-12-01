import { useMemo } from "react";
import { useParams } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import DeviceMetaPanel from "../components/panels/DeviceMetaPanel";
import PortChart from "../components/charts/PortChart";
import RtspOnvifPanel from "../components/panels/RtspOnvifPanel";
import FirmwarePanel from "../components/panels/FirmwarePanel";
import VulnerabilityTable from "../components/tables/VulnerabilityTable";
import MetricCard from "../components/cards/MetricCard";
import { fetchDeviceById, fetchVulnerabilities, fetchSummary, fetchDeviceCves } from "../services/api";
import { mockDeviceDetail, mockSummary, mockDeviceCves } from "../services/mock";

export default function DeviceDetail() {
  const { id } = useParams();

  const { data: device } = useQuery({
    queryKey: ["device", id],
    queryFn: () => fetchDeviceById(id ?? ""),
    enabled: Boolean(id),
    placeholderData: mockDeviceDetail,
  });

  const { data: vulns } = useQuery({
    queryKey: ["device-vulns", id],
    queryFn: () => fetchVulnerabilities(id ?? ""),
    enabled: Boolean(id),
    placeholderData: { items: mockSummary.vulnerabilities },
  });

  const { data: summary } = useQuery({
    queryKey: ["summary"],
    queryFn: fetchSummary,
    placeholderData: mockSummary,
  });

  const { data: cveMapping } = useQuery({
    queryKey: ["device-cves", id],
    queryFn: () => fetchDeviceCves(id ?? ""),
    enabled: Boolean(id),
    placeholderData: mockDeviceCves,
  });

  const deviceData = device ?? mockDeviceDetail;
  const vulnerabilities = vulns?.items ?? mockSummary.vulnerabilities;
  const summaryData = summary ?? mockSummary;

  const metrics = useMemo(() => {
    if (!deviceData) return [];
    const statusSeverity: "low" | "medium" | "high" | "critical" =
      deviceData.status === "vulnerable" ? "critical" : deviceData.status === "online" ? "low" : "medium";
    return [
      { title: "Open Ports", value: deviceData.open_ports?.length ?? 0, severity: "medium" as const },
      { title: "Firmware", value: deviceData.firmware_version ?? "Unknown", severity: "low" as const },
      { title: "Status", value: deviceData.status ?? "unknown", severity: statusSeverity },
      { title: "Geo Exposure", value: deviceData.geo?.external ? "External" : "Internal", severity: "high" as const },
    ];
  }, [deviceData]);

  return (
    <div className="space-y-6">
      <div>
        <p className="text-xs uppercase text-slate-500">Device Detail</p>
        <h1 className="text-3xl font-semibold">{deviceData?.vendor} {deviceData?.model}</h1>
        <p className="text-slate-500 text-sm">IP {deviceData?.ip}:{deviceData?.port}</p>
      </div>

      <section className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        {metrics.map((metric) => (
          <MetricCard key={metric.title} {...metric} />
        ))}
      </section>

      <section className="grid lg:grid-cols-3 gap-4">
        <div className="lg:col-span-2 space-y-4">
          <DeviceMetaPanel device={deviceData} />
          <PortChart data={summaryData.open_ports_detail} />
        </div>
        <RtspOnvifPanel rtsp={summaryData.rtsp} onvif={summaryData.onvif} />
      </section>

      <section className="grid lg:grid-cols-2 gap-4">
        <FirmwarePanel data={summaryData.firmware} cves={cveMapping?.cves ?? mockDeviceCves.cves} />
        <div className="bg-slate-900/70 border border-slate-800 rounded-xl p-4">
          <h3 className="text-lg font-semibold mb-3">Location</h3>
          <p className="text-sm text-slate-400">{deviceData?.geo?.city}, {deviceData?.geo?.country}</p>
          <p className="text-sm text-slate-400">ISP: {deviceData?.geo?.isp ?? "n/a"}</p>
        </div>
      </section>

      <section>
        <VulnerabilityTable items={vulnerabilities} />
      </section>
    </div>
  );
}

