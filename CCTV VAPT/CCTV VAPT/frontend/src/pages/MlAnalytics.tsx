import { useMemo } from "react";
import { useQuery } from "@tanstack/react-query";
import FeatureImportance from "../components/charts/FeatureImportance";
import SeverityDonut from "../components/charts/SeverityDonut";
import MetricCard from "../components/cards/MetricCard";
import AIAssistantPanel from "../components/panels/AIAssistantPanel";
import {
  fetchSummary,
  fetchMlInsights,
  predictRisk,
  predictAttackType,
  recommendFixes,
  fetchMlHistory,
} from "../services/api";
import { defaultFeatureVector, mockMl, mockSummary } from "../services/mock";
import VulnTrendChart from "../components/charts/VulnTrendChart";

export default function MlAnalytics() {
  const { data: summary } = useQuery({
    queryKey: ["summary"],
    queryFn: fetchSummary,
    placeholderData: mockSummary,
  });

  const featureVector = useMemo(() => {
    if (!summary) return defaultFeatureVector;
    const openPorts = summary.open_ports_detail?.length ?? 0;
    const cves =
      summary.vulnerabilities?.filter((v: { severity?: string }) => v.severity === "Critical").length ?? 0;
    return {
      default_credentials: true,
      open_ports_count: openPorts,
      rtsp_anonymous: summary.rtsp?.snapshot_leak ?? false,
      onvif_strength: summary.onvif?.secure ? 8 : 3,
      firmware_age: 720,
      known_cve_count: cves,
      weak_protocols: ["rtsp"],
      attack_surface_score: openPorts * 2,
      global_exposure: 2,
    };
  }, [summary]);

  const insightsQuery = useQuery({
    queryKey: ["ml-insights"],
    queryFn: fetchMlInsights,
    placeholderData: mockMl,
  });

  const riskQuery = useQuery({
    queryKey: ["ml-risk", featureVector],
    queryFn: () => predictRisk(featureVector),
    enabled: Boolean(featureVector),
  });

  const attackQuery = useQuery({
    queryKey: ["ml-attack", featureVector],
    queryFn: () => predictAttackType(featureVector),
    enabled: Boolean(featureVector),
  });

  const fixesQuery = useQuery({
    queryKey: ["ml-fixes", featureVector],
    queryFn: () => recommendFixes(featureVector),
    enabled: Boolean(featureVector),
  });

  const insights = insightsQuery.data ?? mockMl;
  const risk = riskQuery.data ?? { risk_score: 0, severity: "medium", impact_score: 0 };
  const attack = attackQuery.data ?? { predicted_attack: "Reconnaissance", confidence: 0.5 };
  const fixes = fixesQuery.data ?? { recommendations: [], priority: "medium" };

  const historyQuery = useQuery({
    queryKey: ["ml-history"],
    queryFn: () => fetchMlHistory(14),
  });

  const historyItems = historyQuery.data?.items ?? [];
  const futureSummary = historyQuery.data?.future_summary ?? null;
  const avgConfidence = historyItems && historyItems.length
    ? Math.round((historyItems.reduce((s: any, p: any) => s + (p.confidence ?? 0), 0) / historyItems.length) * 100)
    : 0;

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-semibold">Risk Management</h2>
        <p className="text-sm text-slate-500">
          Vulnerability intelligence with machine learning-driven risk predictions and mitigation strategies
        </p>
      </div>
      <section className="grid grid-cols-1 sm:grid-cols-4 gap-4">
        <MetricCard title="Breach Probability" value={`${insights.breach_probability}%`} severity="critical" />
        <MetricCard title="Predicted Attack" value={attack.predicted_attack} severity="high" />
        <MetricCard title="Risk Score" value={risk.risk_score} severity="medium" change={`Impact ${risk.impact_score}`} />
        <MetricCard
          title="Future Vulnerability"
          value={insights.future_vulnerability_prediction ?? "Unknown"}
          severity={
            (insights.future_vulnerability_prediction ?? "").toLowerCase() === "high"
              ? "high"
              : (insights.future_vulnerability_prediction ?? "").toLowerCase() === "low"
                ? "low"
                : "medium"
          }
        />
      </section>
      <section className="grid lg:grid-cols-2 gap-4">
        <FeatureImportance features={insights.feature_importance ?? []} />
        <SeverityDonut data={summary?.severity_breakdown ?? mockSummary.severity_breakdown} />
      </section>
      <section className="bg-slate-900/70 border border-slate-800 rounded-xl p-4">
        <h3 className="text-lg font-semibold mb-3">Mitigation Recommendations</h3>
        <p className="text-xs uppercase tracking-widest text-slate-500 mb-2">Priority {fixes.priority}</p>
        <ul className="space-y-2 text-sm">
          {fixes.recommendations?.map((rec: string) => (
            <li key={rec} className="border border-slate-800 rounded-lg p-3">
              {rec}
            </li>
          ))}
        </ul>
      </section>
      <section className="grid lg:grid-cols-3 gap-4">
        <div className="lg:col-span-2">
          <VulnTrendChart data={historyItems} />
        </div>
        <div className="space-y-4">
          <div className="bg-slate-900/70 border border-slate-800 rounded-xl p-4">
            <h4 className="text-sm text-slate-400">Model Confidence</h4>
            <p className="text-3xl font-semibold">{avgConfidence}%</p>
            <p className="text-xs text-slate-500">Average confidence over predicted window</p>
          </div>

          <div className="bg-slate-900/70 border border-slate-800 rounded-xl p-4">
            <h4 className="text-sm text-slate-400">Future Vulnerabilities (sample)</h4>
            {futureSummary && futureSummary.top_vulnerabilities && futureSummary.top_vulnerabilities.length ? (
              <ul className="mt-3 space-y-3 text-sm">
                {futureSummary.top_vulnerabilities.map((v: any) => (
                  <li key={v.cve} className="border border-slate-800 rounded-lg p-3">
                    <div className="flex items-center justify-between">
                      <div>
                        <div className="font-medium">{v.cve} — {v.title}</div>
                        <div className="text-xs text-slate-500">Severity: <span className={`px-2 py-0.5 rounded text-xs font-medium ${v.severity === 'Critical' ? 'bg-red-600 text-white' : v.severity === 'High' ? 'bg-orange-600 text-white' : v.severity === 'Medium' ? 'bg-yellow-600 text-black' : 'bg-slate-700 text-white'
                          }`}>{v.severity}</span></div>
                      </div>
                      <div className="text-right text-xs">
                        <div className="text-xs">Pred: <a className="text-sky-400 underline" href={`https://nvd.nist.gov/vuln/detail/${v.cve}`} target="_blank" rel="noreferrer">{new Date(v.predicted_date).toLocaleDateString()}</a></div>
                        <div className="text-sm font-semibold">{Math.round((v.likelihood ?? 0) * 100)}%</div>
                      </div>
                    </div>
                    <div className="mt-2 text-xs text-slate-400">{v.title}. <a className="text-sky-400 underline" href={`https://cve.mitre.org/cgi-bin/cvename.cgi?name=${v.cve}`} target="_blank" rel="noreferrer">More</a></div>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="text-xs text-slate-500 mt-2">No sample vulnerabilities available.</p>
            )}
          </div>

          <AIAssistantPanel />
        </div>
      </section>
    </div>
  );
}
