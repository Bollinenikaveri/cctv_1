export const mockSummary = {
  total_devices: 12,
  vulnerable_devices: 5,
  critical_findings: 3,
  open_ports: 24,
  breach_probability_avg: 82,
  severity_breakdown: { Critical: 3, High: 7, Medium: 12, Low: 18 },
  open_ports_detail: [
    { port: 80, latency: 12 },
    { port: 554, latency: 9 },
    { port: 8000, latency: 16 },
  ],
  rtsp: {
    authenticated: false,
    snapshot_leak: true,
    stream_url: "rtsp://demo/stream",
  },
  onvif: {
    secure: false,
    auth: "Digest",
    profiles: 3,
    misconfig: "Anonymous profile enabled",
  },
  firmware: {
    version: "V5.5.82",
    patch_available: true,
    recommended: "V5.6.12",
  },
  vulnerabilities: [
    {
      test_id: "TC-RTSP-001",
      name: "RTSP Default Creds",
      description: "Checks for default RTSP credentials",
      result: "FAIL",
      severity: "Critical",
      owasp_mapping: "A1",
      cctv_top10: "CCTV-02",
      tools: ["hydra"],
      evidence: { request: "rtsp://admin:12345@", response: "Stream accessible" },
    },
  ],
};

export const mockDevices = {
  items: [
    {
      _id: "1",
      vendor: "Hikvision",
      model: "DS-2CD2143",
      ip: "192.168.1.45",
      port: 554,
      firmware_version: "V5.5.82",
      status: "vulnerable",
      geo: { city: "New Delhi", country: "IN", lat: 28.6, lon: 77.2, external: true },
    },
    {
      _id: "2",
      vendor: "Axis",
      model: "Q6000-E",
      ip: "192.168.1.77",
      port: 80,
      firmware_version: "9.80.3",
      status: "online",
      geo: { city: "Mumbai", country: "IN", lat: 19.07, lon: 72.87, external: false },
    },
  ],
};

export const mockMl = {
  breach_probability: 78,
  attack_type: "Credential Stuffing",
  impact_score: 7.9,
  future_vulnerability_prediction: "High",
  feature_importance: [
    { name: "Open Ports", value: 0.32 },
    { name: "Firmware Age", value: 0.28 },
    { name: "Failed Auth", value: 0.21 },
  ],
};

export const mockGlobalExposure = {
  items: [
    {
      _id: "g1",
      ip: "102.54.33.12",
      vendor: "Dahua",
      model: "NVR4108",
      status: "vulnerable",
      exposure_level: "high",
      geo: { city: "Dubai", country: "AE", lat: 25.2, lon: 55.27, external: true },
    },
    {
      _id: "g2",
      ip: "54.201.75.44",
      vendor: "Axis",
      model: "Q6000-E",
      status: "online",
      exposure_level: "medium",
      geo: { city: "New York", country: "US", lat: 40.71, lon: -74, external: true },
    },
  ],
};

export const mockDeviceDetail = {
  _id: "1",
  vendor: "Hikvision",
  model: "DS-2CD2143",
  ip: "192.168.1.45",
  port: 554,
  firmware_version: "V5.5.82",
  status: "vulnerable",
  geo: { city: "New Delhi", country: "IN", lat: 28.6, lon: 77.2, external: true },
  last_seen: "2025-11-20T10:00:00Z",
  open_ports: [23, 80, 554],
};

export const mockScanHistory = [
  {
    scan_id: "scan-1",
    device_id: "1",
    run_at: "2025-11-20T10:30:00Z",
    summary: "Critical issues found on RTSP and Telnet services",
    severity: "critical",
  },
  {
    scan_id: "scan-2",
    device_id: "2",
    run_at: "2025-11-18T15:12:00Z",
    summary: "Firmware upgrade recommended",
    severity: "high",
  },
];

export const mockCves = {
  items: [
    {
      cve_id: "CVE-2025-10010",
      description: "Unrestricted RTSP access on multiple DVR vendors.",
      cvss_score: 8.7,
      severity: "HIGH",
      vector: "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:M",
    },
    {
      cve_id: "CVE-2025-09012",
      description: "ONVIF weak auth fallback leading to privilege escalation.",
      cvss_score: 9.1,
      severity: "CRITICAL",
      vector: "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:C/C:H/I:H/A:H",
    },
  ],
};

export const defaultFeatureVector = {
  default_credentials: true,
  open_ports_count: 4,
  rtsp_anonymous: true,
  onvif_strength: 3,
  firmware_age: 720,
  known_cve_count: 2,
  weak_protocols: ["telnet", "rtsp"],
  attack_surface_score: 18,
  global_exposure: 2,
};

export const mockDeviceCves = {
  device_model: "DS-2CD2143",
  firmware_version: "V5.5.82",
  cves: mockCves.items,
};

