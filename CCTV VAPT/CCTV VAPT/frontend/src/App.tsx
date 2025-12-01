import { Routes, Route, Navigate } from "react-router-dom";
import Dashboard from "./pages/Dashboard";
import Settings from "./pages/Settings";
import GlobalDashboard from "./pages/GlobalDashboard";
import DeviceDetail from "./pages/DeviceDetail";
import MlAnalytics from "./pages/MlAnalytics";
import ScheduledScans from "./pages/ScheduledScans";
import Login from "./pages/Login";
import Signup from "./pages/Signup";
import Sidebar from "./components/layout/Sidebar";
import Topbar from "./components/layout/Topbar";
import ProtectedRoute from "./components/auth/ProtectedRoute";
import { AuthProvider } from "./contexts/AuthContext";
import { ToastProvider } from "./contexts/ToastContext";
import useTheme from "./hooks/useTheme";

function App() {
  useTheme();

  return (
    <AuthProvider>
      <ToastProvider>
        <Routes>
          {/* Public Routes */}
          <Route path="/login" element={<Login />} />
          <Route path="/signup" element={<Signup />} />

          {/* Protected Routes */}
          <Route
            path="/*"
            element={
              <ProtectedRoute>
                <div className="flex bg-slate-950 text-gray-100 min-h-screen">
                  <Sidebar />
                  <div className="flex-1 flex flex-col min-h-screen pl-64">
                    <Topbar />
                    <main className="flex-1 p-6 space-y-6 bg-gradient-to-b from-slate-900 to-slate-950">
                      <Routes>
                        <Route path="/" element={<Dashboard />} />
                        <Route path="/global-radar" element={<GlobalDashboard />} />
                        <Route path="/devices/:id" element={<DeviceDetail />} />
                        <Route path="/scheduled-scans" element={<ScheduledScans />} />
                        <Route path="/ml" element={<MlAnalytics />} />
                        <Route path="/settings" element={<Settings />} />
                        <Route path="*" element={<Navigate to="/" replace />} />
                      </Routes>
                    </main>
                  </div>
                </div>
              </ProtectedRoute>
            }
          />
        </Routes>
      </ToastProvider>
    </AuthProvider>
  );
}

export default App;
