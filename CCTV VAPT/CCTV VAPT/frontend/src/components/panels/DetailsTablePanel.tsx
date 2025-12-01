import { useState } from "react";
import type { ChangeEvent } from "react";

type Detail = {
  organization: string;
  country: string;
  country_code: string;
  city: string;
  region: string;
  postal_code: string;
  latitude: number;
  longitude: number;
  product: string;
  version: string;
  os: string;
  vulnerabilities: string;
  vuln_count: number;
  tags: string;
  is_honeypot: string;
  last_update: string;
  scan_date: string;
};

type Props = {
  details: Detail[];
};

export default function DetailsTablePanel({ details = [] }: Props) {
  const [search, setSearch] = useState("");

  const handleSearchChange = (e: ChangeEvent<HTMLInputElement>) => {
    setSearch(e.target.value);
  };

  const filteredDetails = details.filter((detail) => {
    const term = search.toLowerCase();
    return (
      (detail.organization && detail.organization.toLowerCase().includes(term)) ||
      (detail.product && detail.product.toLowerCase().includes(term))
    );
  });

  return (
    <div className="bg-slate-900/70 border border-slate-800 rounded-xl p-4">
      <div className="flex justify-between mb-3">
        <div>
          <h3 className="text-lg font-semibold">Device Details</h3>
          <p className="text-sm text-slate-500">Details from CCTV database</p>
        </div>
        <input
          type="search"
          placeholder="Search organization / product"
          className="bg-slate-800 px-3 py-2 rounded-lg text-sm border border-slate-700"
          value={search}
          onChange={handleSearchChange}
        />
      </div>
      <div className="overflow-x-auto">
        <table className="min-w-full text-sm">
          <thead className="text-slate-400">
            <tr>
              <th className="text-left py-2">Organization</th>
              <th>Product</th>
              <th>Version</th>
              <th>Vuln Count</th>
              <th>OS</th>
              <th>City</th>
              <th>Country</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800">
            {filteredDetails.slice(0, 10).map((detail, index) => (
              <tr key={index} className="hover:bg-slate-800/30">
                <td className="py-2 font-semibold">{detail.organization || "Unknown"}</td>
                <td>{detail.product || "Unknown"}</td>
                <td>{detail.version || "N/A"}</td>
                <td>{detail.vuln_count || 0}</td>
                <td>{detail.os || "N/A"}</td>
                <td>{detail.city || "N/A"}</td>
                <td>{detail.country || "N/A"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
