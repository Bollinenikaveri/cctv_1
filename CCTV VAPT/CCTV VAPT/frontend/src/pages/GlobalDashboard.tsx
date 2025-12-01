import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import GeoMap from "../components/charts/GeoMap";
import MetricCard from "../components/cards/MetricCard";
import ShodanSearchBar from "../components/common/ShodanSearchBar";
import {
  fetchSummary,
  fetchAllDetails,
  fetchGeographicAnalytics,
} from "../services/api";
import { mockSummary } from "../services/mock";

export default function GlobalDashboard() {
  const [searchResults, setSearchResults] = useState<any>(null);
  const [isSearching, setIsSearching] = useState(false);

  const { data: summary } = useQuery({
    queryKey: ["summary"],
    queryFn: fetchSummary,
    placeholderData: mockSummary,
  });

  const { data: allDetails } = useQuery({
    queryKey: ["allDetails"],
    queryFn: fetchAllDetails,
  });

  const { data: geoAnalytics } = useQuery({
    queryKey: ["geoAnalytics"],
    queryFn: fetchGeographicAnalytics,
  });

  const handleShodanSearch = async (model: string, location: string) => {
    setIsSearching(true);
    setSearchResults(null);
    try {
      // Call backend Shodan API
      const response = await fetch(`${import.meta.env.VITE_API_BASE || "http://localhost:8000/api/v1"}/shodan/search?model=${encodeURIComponent(model)}&location=${encodeURIComponent(location)}`, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('auth_token')}`
        }
      });

      if (!response.ok) {
        throw new Error(`Search failed: ${response.statusText}`);
      }

      const data = await response.json();
      setSearchResults({
        query: { model, location },
        count: data.count,
        devices: data.devices,
        message: data.count === 0 ? "No devices found or Shodan API key not configured" : undefined
      });
    } catch (error: any) {
      console.error("Shodan search failed:", error);
      setSearchResults({
        query: { model, location },
        count: 0,
        devices: [],
        message: error.message || "Search failed"
      });
    } finally {
      setIsSearching(false);
    }
  };

  const summaryData = summary ?? mockSummary;
  const detailsData = searchResults?.devices || allDetails?.data || [];

  // Convert Shodan results or details to map points
  const geoPoints = (searchResults?.devices || detailsData)
    .filter((d: any) => {
      // For Shodan results, we might need to parse location
      if (searchResults?.devices) {
        return d.ip; // Shodan devices should have IP
      }
      return d.latitude && d.longitude;
    })
    .map((d: any) => {
      // Handle Shodan device format
      if (searchResults?.devices && d.ip) {
        // Parse location string to get city/country
        const locationParts = d.location?.split(',') || [];
        const city = locationParts[0]?.trim() || '';
        const country = locationParts[locationParts.length - 1]?.trim() || '';

        return {
          _id: `${d.ip}-${d.port}`,
          vuln_count: d.cves?.length || 0,
          geo: {
            lat: d.lat || 0, // Shodan should provide lat/lon
            lon: d.lon || 0,
            external: true,
            city: city,
            country: country,
          },
          ip_address: d.ip,
          port: d.port,
        };
      }

      // Handle existing details format
      return {
        _id: d._id ?? `${d.ip_address}-${d.port}`,
        vuln_count: d.vuln_count ?? 0,
        geo: {
          lat: d.latitude,
          lon: d.longitude,
          external: d.external ?? false,
          city: d.city,
          country: d.country,
        },
      };
    })
    .filter((d: any) => d.geo.lat && d.geo.lon); // Only show if we have coordinates

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Global Radar</h1>
        <p className="text-slate-400 text-sm">Real-time global device exposure and vulnerability tracking powered by Shodan</p>
      </div>

      <ShodanSearchBar onSearch={handleShodanSearch} isLoading={isSearching} />

      {searchResults && (
        <div className="bg-blue-900/20 border border-blue-500/40 rounded-xl p-3 text-sm">
          <p className="text-blue-300">
            Search results for: <span className="font-semibold">{searchResults.query.model || "All models"}</span>
            {searchResults.query.location && <span> in <span className="font-semibold">{searchResults.query.location}</span></span>}
          </p>
          <p className="text-slate-400 text-xs mt-1">{searchResults.message || `Found ${searchResults.count || 0} devices`}</p>
        </div>
      )}


      {/* Metrics */}
      <section className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <MetricCard
          title="Total Devices"
          value={searchResults?.count || summaryData.total_devices}
        />
        <MetricCard
          title="Global Vulnerable"
          value={searchResults?.devices?.filter((d: any) => d.cves?.length > 0).length || summaryData.vulnerable_devices}
          severity="high"
        />
        <MetricCard
          title="Critical Findings"
          value={searchResults?.devices?.filter((d: any) => d.cves?.length >= 3).length || summaryData.critical_findings}
          severity="critical"
        />
        <MetricCard
          title="Countries"
          value={searchResults?.devices ? new Set(searchResults.devices.map((d: any) => d.location)).size : 0}
        />
      </section>

      {/* Shodan Results Table */}
      {searchResults && searchResults.devices && searchResults.devices.length > 0 && (
        <section className="bg-slate-900/70 border border-slate-800 rounded-xl p-4">
          <h2 className="text-xl font-semibold mb-4">Shodan Search Results ({searchResults.count} devices)</h2>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="border-b border-slate-700">
                <tr className="text-left text-slate-400">
                  <th className="pb-2 px-2">IP Address</th>
                  <th className="pb-2 px-2">Port</th>
                  <th className="pb-2 px-2">Product</th>
                  <th className="pb-2 px-2">Location</th>
                  <th className="pb-2 px-2">ISP</th>
                  <th className="pb-2 px-2">CVEs</th>
                </tr>
              </thead>
              <tbody>
                {searchResults.devices.map((device: any, idx: number) => (
                  <tr key={idx} className="border-b border-slate-800/50 hover:bg-slate-800/30">
                    <td className="py-2 px-2 font-mono text-cyan-400">{device.ip}</td>
                    <td className="py-2 px-2">{device.port}</td>
                    <td className="py-2 px-2">{device.model || device.product || "Unknown"}</td>
                    <td className="py-2 px-2 text-xs">{device.location}</td>
                    <td className="py-2 px-2 text-xs">{device.isp || "N/A"}</td>
                    <td className="py-2 px-2">
                      {device.cves && device.cves.length > 0 ? (
                        <span className="px-2 py-1 bg-red-900/30 text-red-400 rounded text-xs">
                          {device.cves.length} CVEs
                        </span>
                      ) : (
                        <span className="text-slate-500 text-xs">None</span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}

      {/* Map */}
      <section>
        <GeoMap devices={geoPoints} />
      </section>
    </div>
  );
}
