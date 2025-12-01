import type { ApexOptions } from "apexcharts";
import ReactApexChart from "react-apexcharts";

type Feature = {
  name: string;
  value: number;
};

type Props = {
  features: Feature[];
};

export default function FeatureImportance({ features = [] }: Props) {
  const options: ApexOptions = {
    chart: { background: "transparent" },
    theme: { mode: "dark" },
    plotOptions: { bar: { horizontal: true } },
    xaxis: {
      categories: features.map((f) => f.name),
      labels: { style: { colors: "#94a3b8" } },
    },
    colors: ["#f59e0b"],
  };

  const series = [{ name: "Weight", data: features.map((f) => Number((f.value * 100).toFixed(2))) }];

  return (
    <div className="bg-slate-900/70 border border-slate-800 rounded-xl p-4">
      <h3 className="font-semibold mb-2">ML Feature Importance</h3>
      <ReactApexChart type="bar" height={260} options={options} series={series} />
    </div>
  );
}

