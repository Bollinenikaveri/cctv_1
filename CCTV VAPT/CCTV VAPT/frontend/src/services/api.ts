import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE || "http://localhost:8000/api/v1",
});

// Add JWT token to all requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("auth_token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export const fetchSummary = () => api.get("/reports/summary").then((res) => res.data);
export const fetchDevices = () => api.get("/devices").then((res) => res.data);
export const fetchDetailsStats = () => api.get("/details/stats").then((res) => res.data);
export const fetchAllDetails = () => api.get("/details/all").then((res) => res.data);
export const fetchDetailsGeodata = () => api.get("/details/geodata").then((res) => res.data);
export const fetchDeviceById = (id: string) => api.get(`/devices/${id}`).then((res) => res.data);
export const fetchMlInsights = () => api.get("/analytics/ml-insights").then((res) => res.data);
export const fetchVulnerabilities = (deviceId: string) =>
  api.get(`/scans/${deviceId}/vulnerabilities`).then((res) => res.data);
export const fetchScanHistory = () => api.get("/reports/scan-history").then((res) => res.data);
export const fetchRecentCves = () => api.get("/cve/recent").then((res) => res.data);
export const fetchDeviceCves = (deviceId: string) => api.get(`/cve/device/${deviceId}`).then((res) => res.data);
export const askAiAssistant = (prompt: string) =>
  api.post("/ai/assist", { prompt }).then((res) => res.data);

export const discoverGlobal = (query = "cctv port:554") =>
  api.post("/discover/global-shodan", { query }).then((res) => res.data);

export const discoverByModel = (vendor: string, model: string) =>
  api.post("/discover/by-model", { vendor, model }).then((res) => res.data);

export const discoverIpRange = (start: string, end: string) =>
  api.post("/discover/ip-range", { start_ip: start, end_ip: end }).then((res) => res.data);

export const discoverDevices = () => api.post("/devices/discover").then((res) => res.data);

export const runFullScan = (deviceId: string) =>
  api.post(`/scans/${deviceId}/run`).then((res) => res.data);

export const predictRisk = (payload: any) => api.post("/ml/predict-risk", payload).then((res) => res.data);
export const predictAttackType = (payload: any) =>
  api.post("/ml/predict-attack-type", payload).then((res) => res.data);
export const recommendFixes = (payload: any) =>
  api.post("/ml/recommend-fixes", payload).then((res) => res.data);

export const fetchMlHistory = (days = 14) => api.get(`/analytics/ml-history?days=${days}`).then((res) => res.data);

export const addDevice = (deviceData: any) => api.post("/details/add", deviceData).then((res) => res.data);

export const fetchGeographicAnalytics = () => api.get("/details/analytics/geographic").then((res) => res.data);
export const fetchOrganizationAnalytics = () => api.get("/details/analytics/organizations").then((res) => res.data);
export const fetchProductAnalytics = () => api.get("/details/analytics/products").then((res) => res.data);

// Scan Orchestration API (NEW)
export const runOrchestratedScan = (payload: {
  mode?: string;
  ip_range?: string;
  vendor?: string;
  model?: string;
  country?: string;
  max_devices?: number;
}) => api.post("/scan/orchestrated", payload).then((res) => res.data);

export const fetchScanResult = (scanId: string) =>
  api.get(`/scan/orchestrated/${scanId}`).then((res) => res.data);

export const fetchRecentScans = (limit = 10) =>
  api.get(`/scan/orchestrated/recent?limit=${limit}`).then((res) => res.data);

// Real Network Scan API
export const runRealNetworkScan = (data: { target: string; scan_type?: string }) =>
  api.post("/scan/real-network", data).then((res) => res.data);

export const getRealNetworkScanResult = (scanId: string) =>
  api.get(`/scan/real-network/${scanId}`).then((res) => res.data);

export const runAutoNetworkScan = (data: { scan_type?: string } = {}) =>
  api.post("/scan/auto-network", data).then((res) => res.data);

export const getScanStatus = (scanId: string) =>
  api.get(`/scan/status/${scanId}`).then((res) => res.data);

// Authentication API
export const signup = (name: string, email: string, password: string) =>
  api.post("/auth/signup", { name, email, password }).then((res) => res.data);

export const login = (email: string, password: string) =>
  api.post("/auth/login", { email, password }).then((res) => res.data);

export const getCurrentUser = () => api.get("/auth/me").then((res) => res.data);

export const logout = () => api.post("/auth/logout").then((res) => res.data);

export const googleLogin = (token: string) =>
  api.post("/auth/google", { token }).then((res) => res.data);

// Settings API
export const getNotificationSettings = () =>
  api.get("/settings/notifications").then((res) => res.data);

export const updateNotificationSettings = (settings: any) =>
  api.post("/settings/notifications", settings).then((res) => res.data);

export const sendTestEmail = (email: string) =>
  api.post("/settings/test-email", { email }).then((res) => res.data);


// Scheduled Scans API
export const createSchedule = (scheduleData: any) =>
  api.post("/schedules", scheduleData).then((res) => res.data);

export const fetchSchedules = () =>
  api.get("/schedules").then((res) => res.data);

export const fetchSchedule = (scheduleId: string) =>
  api.get(`/schedules/${scheduleId}`).then((res) => res.data);

export const updateSchedule = (scheduleId: string, updates: any) =>
  api.put(`/schedules/${scheduleId}`, updates).then((res) => res.data);

export const deleteSchedule = (scheduleId: string) =>
  api.delete(`/schedules/${scheduleId}`).then((res) => res.data);

export const toggleSchedule = (scheduleId: string) =>
  api.post(`/schedules/${scheduleId}/toggle`).then((res) => res.data);

// Scan Status API
export const fetchScanStatuses = (status?: string, limit = 50) => {
  const params = new URLSearchParams();
  if (status) params.append("status", status);
  params.append("limit", limit.toString());
  return api.get(`/scan-status?${params.toString()}`).then((res) => res.data);
};

export const fetchScanStatus = (scanId: string) =>
  api.get(`/scan-status/${scanId}`).then((res) => res.data);

export const fetchScanEvents = (scanId: string, limit = 100) =>
  api.get(`/scan-status/${scanId}/events?limit=${limit}`).then((res) => res.data);

export const startDeviceScan = (deviceId: string) =>
  api.post(`/scan-status/${deviceId}/start`).then((res) => res.data);

export const fetchActiveScanCount = () =>
  api.get("/scan-status/active/count").then((res) => res.data);

// WebSocket connection helper
export const connectToScanStatus = (scanId: string, onMessage: (event: any) => void) => {
  const token = localStorage.getItem("auth_token");
  const wsUrl = `${import.meta.env.VITE_WS_BASE || "ws://localhost:8000"}/api/v1/ws/scan-status/${scanId}${token ? `?token=${token}` : ""}`;

  const ws = new WebSocket(wsUrl);

  ws.onopen = () => {
    console.log(`WebSocket connected to scan: ${scanId}`);
  };

  ws.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data);
      onMessage(data);
    } catch (e) {
      console.error("Failed to parse WebSocket message:", e);
    }
  };

  ws.onerror = (error) => {
    console.error("WebSocket error:", error);
  };

  ws.onclose = () => {
    console.log(`WebSocket disconnected from scan: ${scanId}`);
  };

  // Send ping every 30 seconds to keep connection alive
  const pingInterval = setInterval(() => {
    if (ws.readyState === WebSocket.OPEN) {
      ws.send(JSON.stringify({ type: "ping" }));
    }
  }, 30000);

  return {
    ws,
    close: () => {
      clearInterval(pingInterval);
      ws.close();
    }
  };
};

// AI Assistant API
export const askAssistant = (payload: { message: string; deviceId?: string; scanId?: string }) =>
  api.post("/ai/chat", payload).then((res) => res.data);

export const buildAiIndex = () => api.post("/ai/build-index").then((res) => res.data);

export default api;



