import { MapContainer, TileLayer, CircleMarker, Popup } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';

type Device = {
  _id: string;
  vuln_count?: number;
  geo?: { lat?: number; lon?: number; external?: boolean; city?: string; country?: string };
};

type Props = {
  devices: Device[];
};

// Determine severity level and color based on vulnerability count
const getSeverityColor = (vulnCount: number = 0): string => {
  if (vulnCount >= 20) return "#ef4444"; // Critical - red
  if (vulnCount >= 10) return "#f97316"; // High - orange
  if (vulnCount >= 5) return "#eab308"; // Medium - yellow
  if (vulnCount > 0) return "#3b82f6"; // Low - blue
  return "#22c55e"; // Safe - green
};

const getSeverityLabel = (vulnCount: number = 0): string => {
  if (vulnCount >= 20) return "Critical";
  if (vulnCount >= 10) return "High";
  if (vulnCount >= 5) return "Medium";
  if (vulnCount > 0) return "Low";
  return "Safe";
};

export default function GeoMap({ devices = [] }: Props) {
  const validDevices = devices.filter((d) => d.geo?.lat && d.geo?.lon);

  return (
    <div className="bg-slate-900/70 border border-slate-800 rounded-xl p-4">
      <div className="flex justify-between items-center mb-2">
        <h3 className="font-semibold">Geolocation & Vulnerability Map (Satellite View)</h3>
        <div className="flex gap-3 text-xs">
          <div className="flex items-center gap-1">
            <div className="w-3 h-3 rounded-full bg-red-500"></div>
            <span>Critical (≥20)</span>
          </div>
          <div className="flex items-center gap-1">
            <div className="w-3 h-3 rounded-full bg-orange-500"></div>
            <span>High (10-19)</span>
          </div>
          <div className="flex items-center gap-1">
            <div className="w-3 h-3 rounded-full bg-yellow-500"></div>
            <span>Medium (5-9)</span>
          </div>
          <div className="flex items-center gap-1">
            <div className="w-3 h-3 rounded-full bg-blue-500"></div>
            <span>Low (1-4)</span>
          </div>
          <div className="flex items-center gap-1">
            <div className="w-3 h-3 rounded-full bg-green-500"></div>
            <span>Safe (0)</span>
          </div>
        </div>
      </div>
      <div className="h-72 rounded-lg overflow-hidden">
        <MapContainer
          center={[20, 0]}
          zoom={2}
          style={{ height: '100%', width: '100%' }}
          className="z-0"
        >
          {/* Satellite Tile Layer from Esri */}
          <TileLayer
            attribution='&copy; <a href="https://www.esri.com/">Esri</a>'
            url="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
            maxZoom={19}
          />

          {/* Optional: Add labels overlay */}
          <TileLayer
            attribution='&copy; <a href="https://www.esri.com/">Esri</a>'
            url="https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Boundaries_and_Places/MapServer/tile/{z}/{y}/{x}"
            maxZoom={19}
          />

          {validDevices.map((device) => {
            const color = getSeverityColor(device.vuln_count);
            const severity = getSeverityLabel(device.vuln_count);

            return (
              <CircleMarker
                key={device._id}
                center={[
                  device.geo!.lat! + (Math.random() - 0.5) * 0.01,
                  device.geo!.lon! + (Math.random() - 0.5) * 0.01
                ]}
                radius={8}
                pathOptions={{
                  fillColor: color,
                  fillOpacity: 0.8,
                  color: '#fff',
                  weight: 2,
                }}
              >
                <Popup>
                  <div className="text-sm">
                    <div className="font-semibold">{device.geo?.city}, {device.geo?.country}</div>
                    <div className="text-xs mt-1">
                      <span className="font-medium">Severity:</span> {severity}
                    </div>
                    <div className="text-xs">
                      <span className="font-medium">Vulnerabilities:</span> {device.vuln_count || 0}
                    </div>
                  </div>
                </Popup>
              </CircleMarker>
            );
          })}
        </MapContainer>
      </div>
    </div>
  );
}
