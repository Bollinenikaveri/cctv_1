import type { ApexOptions } from "apexcharts";
import ReactApexChart from "react-apexcharts";

type TrendData = {
  date: string;
  predicted_vulnerabilities: number;
  confidence: number;
};

type Props = {
  data: TrendData[];
};

export default function VulnTrendChart({ data = [] }: Props) {
  const options: ApexOptions = {
    chart: {
      id: "vuln-trend",
      background: "transparent",
      toolbar: { show: false },
    },
    theme: { mode: "dark" },
    xaxis: {
      categories: data.map((d) => new Date(d.date).toLocaleDateString()),
      labels: { style: { colors: "#94a3b8" } },
      axisBorder: { show: false },
      axisTicks: { show: false },
    },
    yaxis: {
      labels: { style: { colors: "#94a3b8" } },
    },
    colors: ["#f43f5e"],
    grid: { borderColor: "#1e293b", strokeDashArray: 4 },
    dataLabels: { enabled: false },
    stroke: { curve: "smooth", width: 2 },
    fill: {
      type: "gradient",
      gradient: {
        shadeIntensity: 1,
        opacityFrom: 0.7,
        opacityTo: 0.3,
        stops: [0, 90, 100],
      },
    },
    tooltip: {
      theme: "dark",
      y: {
        formatter: (val) => val.toFixed(2),
      },
    },
  };

  const series = [
    {
      name: "Predicted Vulnerabilities",
      data: data.map((d) => d.predicted_vulnerabilities),
    },
  ];

  return (
    <div className="bg-slate-900/70 border border-slate-800 rounded-xl p-4">
      <h4 className="text-sm text-slate-400 mb-2">Predicted Vulnerabilities (next days)</h4>
      <ReactApexChart options={options} series={series} type="area" height={240} />
      <p className="text-xs text-slate-500 mt-3 italic">
        Forecast of potential new vulnerabilities based on historical trends and current exposure.
      </p>
    </div>
  );
}
