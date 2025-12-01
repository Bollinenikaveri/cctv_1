import api from "../../services/api";

const endpoints = [
  { label: "PDF", url: "/reports/export/pdf" },
  { label: "CSV", url: "/exports/csv/vulnerabilities" },
];

export default function DataExportButtons() {
  const handleClick = async (url: string) => {
    const response = await api.get(url, { responseType: "blob" });
    const blob = new Blob([response.data]);
    const link = document.createElement("a");
    link.href = URL.createObjectURL(blob);
    link.download = url.includes("pdf") ? "vapt-report.pdf" : "findings.csv";
    link.click();
  };

  return (
    <div className="flex gap-2">
      {endpoints.map((btn) => (
        <button
          key={btn.label}
          onClick={() => handleClick(btn.url)}
          className="px-3 py-2 text-xs border border-slate-800 rounded-lg hover:bg-slate-800"
        >
          Export {btn.label}
        </button>
      ))}
    </div>
  );
}



