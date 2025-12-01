import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useAuth } from "../../contexts/AuthContext";
import { useToast } from "../../contexts/ToastContext";
import { runOrchestratedScan } from "../../services/api";
import RunScanModal from "../modals/RunScanModal";

export default function Topbar() {
  const { user, logout } = useAuth();
  const { showToast } = useToast();
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [isScanModalOpen, setIsScanModalOpen] = useState(false);

  const handleLogout = async () => {
    try {
      await logout();
      showToast("Logged out successfully", "success");
      navigate("/login");
    } catch (error: any) {
      showToast(error.message || "Logout failed", "error");
    }
  };

  const scanMutation = useMutation({
    mutationFn: (payload: { mode: string; ip_range: string }) => runOrchestratedScan(payload),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["devices"] });
      queryClient.invalidateQueries({ queryKey: ["summary"] });
      queryClient.invalidateQueries({ queryKey: ["allDetails"] });
      showToast("Scan completed successfully", "success");
      setIsScanModalOpen(false);
      navigate("/");
    },
    onError: (err: any) => {
      showToast(err?.response?.data?.detail || err?.message || "Scan failed", "error");
    },
  });

  const handleScanSubmit = (ips: string[]) => {
    if (ips.length > 0) {
      scanMutation.mutate({
        mode: "local",
        ip_range: ips[0]
      });
    }
  };

  return (
    <header className="sticky top-0 z-10 backdrop-blur bg-slate-950/80 border-b border-slate-900">
      <div className="flex items-center justify-between px-6 py-4">
        <div>
          <p className="text-xs uppercase tracking-widest text-slate-500">Real-time posture</p>
          <h2 className="text-xl font-semibold">Cyber Sankalp — Automated CCTV VAPT</h2>
        </div>
        <div className="flex items-center gap-4">
          {/* Run Scan Button */}
          <button
            onClick={() => setIsScanModalOpen(true)}
            className="px-4 py-2 bg-gradient-to-r from-cyan-600 to-green-600 hover:from-cyan-500 hover:to-green-500 text-white rounded-lg font-medium transition-all shadow-lg shadow-cyan-500/20 flex items-center gap-2"
          >
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
            </svg>
            Run Scan
          </button>

          {user && (
            <>
              <div className="flex items-center gap-3 px-4 py-2 bg-slate-900/50 rounded-lg border border-slate-800">
                <div className="w-8 h-8 rounded-full bg-gradient-to-br from-cyan-500 to-green-500 flex items-center justify-center text-white text-sm font-semibold">
                  {user.name?.charAt(0).toUpperCase() || "U"}
                </div>
                <div>
                  <p className="text-sm font-medium text-white">{user.name}</p>
                  <p className="text-xs text-slate-400 capitalize">{user.role}</p>
                </div>
              </div>

              {/* Logout Button */}
              <button
                onClick={handleLogout}
                className="px-3 py-2 bg-red-500/10 text-red-400 hover:bg-red-500/20 rounded-lg transition text-sm font-medium flex items-center gap-2"
                title="Logout"
              >
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1" />
                </svg>
                <span>Logout</span>
              </button>
            </>
          )}
        </div>
      </div>

      {/* Run Scan Modal */}
      <RunScanModal
        isOpen={isScanModalOpen}
        onClose={() => setIsScanModalOpen(false)}
        onSubmit={handleScanSubmit}
      />
    </header>
  );
}
