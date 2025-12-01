import type { ApexOptions } from "apexcharts";
import ReactApexChart from "react-apexcharts";

type Props = {
  data: Record<string, number>;
};

export default function SeverityDonut({ data = {} }: Props) {
  const labels = Object.keys(data);
  const series = Object.values(data);
  const options: ApexOptions = {
    chart: { background: "transparent" },
    labels,
    theme: { mode: "dark" },
    colors: ["#f87171", "#fb923c", "#facc15", "#22d3ee", "#22c55e"],
    legend: { labels: { colors: "#94a3b8" } },
    dataLabels: { enabled: true },
  };

  return (
    <div className="bg-slate-900/70 border border-slate-800 rounded-xl p-4">
      <h3 className="font-semibold mb-2">Severity Distribution</h3>
      <ReactApexChart type="donut" height={260} series={series} options={options} />
    </div>
  );
}

