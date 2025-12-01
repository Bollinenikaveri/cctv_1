import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import MetricCard from "../components/cards/MetricCard";
import DeviceDiscoveryPanel from "../components/panels/DeviceDiscoveryPanel";
import SeverityDonut from "../components/charts/SeverityDonut";
import FeatureImportance from "../components/charts/FeatureImportance";
import PortChart from "../components/charts/PortChart";
import RtspOnvifPanel from "../components/panels/RtspOnvifPanel";
import VulnerabilityTable from "../components/tables/VulnerabilityTable";
import DeviceDetailsPanel from "../components/panels/DeviceDetailsPanel";
import AIAssistantPanel from "../components/panels/AIAssistantPanel";
import { fetchSummary, fetchMlInsights, fetchAllDetails } from "../services/api";
import { mockSummary, mockMl } from "../services/mock";

export default function Dashboard() {
  const [isAiPanelOpen, setIsAiPanelOpen] = useState(false);
  const [scanResults, setScanResults] = useState<any>(null);

  const { data: summary } = useQuery({
    queryKey: ["summary"],
    queryFn: fetchSummary,
    placeholderData: mockSummary,
  });

  const { data: allDetails, refetch: refetchDetails } = useQuery({
    queryKey: ["allDetails"],
    queryFn: fetchAllDetails,
  });

  const { data: ml } = useQuery({
    queryKey: ["ml"],
    queryFn: fetchMlInsights,
    placeholderData: mockMl,
  });

  const summaryData = scanResults?.summary || summary || mockSummary;
  const detailsData = scanResults?.devices || allDetails?.data || [];
  const mlData = ml ?? mockMl;

  const deviceList = detailsData.map((d: any) => ({
    _id: d._id ?? `${d.ip_address}-${d.port}`,
    vendor: d.vendor ?? d.product?.split(' ')[0] ?? "Unknown",
    model: d.model ?? d.product?.split(' ')[1] ?? "Unknown",
    ip: d.ip_address,
    port: d.port,
    firmware_version: d.version,
    status: d.vuln_count > 0 ? "VULNERABLE" : "ONLINE",
    geo: {
      city: d.city,
      country: d.country,
    },
  }));

  const critical = detailsData.filter((d: any) => d.vuln_count >= 20).length;
  const high = detailsData.filter((d: any) => d.vuln_count >= 10 && d.vuln_count < 20).length;
  const medium = detailsData.filter((d: any) => d.vuln_count >= 5 && d.vuln_count < 10).length;
  const low = detailsData.filter((d: any) => d.vuln_count > 0 && d.vuln_count < 5).length;
  const safe = detailsData.filter((d: any) => d.vuln_count === 0).length;
  const severityData = { Critical: critical, High: high, Medium: medium, Low: low, Safe: safe };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Dashboard</h1>
        <p className="text-slate-400 text-sm">Real-time CCTV vulnerability assessment and monitoring</p>
      </div>

      <>
        {/* Show everything BEFORE scan or if no scan results */}
        {(!scanResults || detailsData.length === 0) && (
          <>
            <section className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
              <MetricCard title="Total CCTV Cameras" value={summaryData.total_devices} />
              <MetricCard title="Vulnerable Devices" value={summaryData.vulnerable_devices} severity="high" />
              <MetricCard title="Critical Findings" value={summaryData.critical_findings} severity="critical" />
              <MetricCard title="Avg Breach Probability" value={`${summaryData.breach_probability_avg}%`} severity="medium" />
            </section>

            <section className="grid lg:grid-cols-2 gap-4">
              <DeviceDiscoveryPanel devices={deviceList} />
              <div className="space-y-4">
                <SeverityDonut data={severityData} />
                <FeatureImportance features={mlData.feature_importance} />
              </div>
            </section>

            <section className="grid lg:grid-cols-2 gap-4">
              <PortChart data={summaryData.open_ports_detail} />
              <RtspOnvifPanel rtsp={summaryData.rtsp} onvif={summaryData.onvif} />
            </section>

            <section>
              <h2 className="text-xl font-semibold mb-4">Vulnerability Summary</h2>
              <VulnerabilityTable items={summaryData.vulnerabilities} />
            </section>
          </>
        )}

        {/* Show ONLY device details panel AFTER scan */}
        {scanResults && detailsData.length > 0 && (
          <section>
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-xl font-semibold">Scanned Camera Details</h2>
              <button
                onClick={() => {
                  setScanResults(null);
                  refetchDetails();
                }}
                className="px-4 py-2 bg-gray-700 hover:bg-gray-600 rounded-lg transition text-sm"
              >
                ← Back to Dashboard
              </button>
            </div>
            <DeviceDetailsPanel device={detailsData[0]} />
          </section>
        )}
      </>

      {/* AI Assistant Floating Button */}
      <button
        onClick={() => setIsAiPanelOpen(!isAiPanelOpen)}
        className="fixed bottom-6 right-6 w-14 h-14 bg-gradient-to-br from-blue-600 to-cyan-500 hover:from-blue-500 hover:to-cyan-400 rounded-full shadow-lg flex items-center justify-center z-50 transition-transform hover:scale-110"
        title="Ask AI Security Assistant"
      >
        <img src="/ai-chatbot-icon.svg?v=3" alt="AI" className="w-10 h-10" />
      </button>

      {/* AI Assistant Panel */}
      {isAiPanelOpen && (
        <div className="fixed bottom-24 right-6 w-96 h-[600px] z-50 animate-in slide-in-from-bottom-10 fade-in duration-300">
          <AIAssistantPanel
            onClose={() => setIsAiPanelOpen(false)}
            deviceId={scanResults ? detailsData[0]?._id : undefined}
            deviceName={scanResults ? `${detailsData[0]?.vendor} ${detailsData[0]?.model}` : undefined}
          />
        </div>
      )}
    </div>
  );
}
