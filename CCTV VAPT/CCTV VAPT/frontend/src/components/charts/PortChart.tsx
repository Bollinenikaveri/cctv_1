import type { ApexOptions } from "apexcharts";
import ReactApexChart from "react-apexcharts";

type PortRecord = {
  port: number;
  service?: string;
  count?: number;
  latency?: number;
};

type Props = {
  data: PortRecord[];
};

export default function PortChart({ data = [] }: Props) {
  const options: ApexOptions = {
    chart: { background: "transparent", toolbar: { show: false } },
    theme: { mode: "dark" },
    xaxis: {
      categories: data.map((item) => `${item.port} (${item.service || 'Unknown'})`),
      labels: {
        style: { colors: "#94a3b8" },
        rotate: -45,
        rotateAlways: false
      }
    },
    yaxis: [
      {
        title: { text: "Device Count", style: { color: "#38bdf8" } },
        labels: { style: { colors: "#94a3b8" } }
      },
      {
        opposite: true,
        title: { text: "Latency (ms)", style: { color: "#f59e0b" } },
        labels: { style: { colors: "#94a3b8" } }
      }
    ],
    colors: ["#38bdf8", "#f59e0b"],
    grid: { borderColor: "#1e293b" },
    dataLabels: { enabled: false },
    legend: {
      position: "top",
      labels: { colors: "#94a3b8" }
    },
    plotOptions: {
      bar: {
        columnWidth: "70%"
      }
    }
  };

  const series = [
    {
      name: "Devices",
      type: "column",
      data: data.map((item) => item.count || 0)
    },
    {
      name: "Latency",
      type: "line",
      data: data.map((item) => item.latency || 0)
    }
  ];

  return (
    <div className="bg-slate-900/70 border border-slate-800 rounded-xl p-4">
      <div className="flex justify-between items-center mb-3">
        <div>
          <h3 className="font-semibold">Port Distribution</h3>
          <p className="text-sm text-slate-500">Top open ports by device count</p>
        </div>
        <div className="flex gap-2">
          <button className="btn-filter">TCP</button>
          <button className="btn-filter">UDP</button>
        </div>
      </div>
      <ReactApexChart type="line" height={280} options={options} series={series} />
    </div>
  );
}


