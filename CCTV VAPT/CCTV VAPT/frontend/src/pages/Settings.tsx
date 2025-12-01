import { useState } from "react";
import { useAuth } from "../contexts/AuthContext";
import { useToast } from "../contexts/ToastContext";

export default function Settings() {
  const { user } = useAuth();
  const { showToast } = useToast();
  const [darkMode, setDarkMode] = useState(true);
  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");

  const handleDarkModeToggle = () => {
    setDarkMode(!darkMode);
    showToast(`Dark mode ${!darkMode ? 'enabled' : 'disabled'}`, "success");
    // Here you would typically update the theme in your app context
  };

  const handlePasswordChange = (e: React.FormEvent) => {
    e.preventDefault();

    if (!currentPassword || !newPassword || !confirmPassword) {
      showToast("Please fill in all fields", "error");
      return;
    }

    if (newPassword !== confirmPassword) {
      showToast("New passwords do not match", "error");
      return;
    }

    if (newPassword.length < 8) {
      showToast("Password must be at least 8 characters", "error");
      return;
    }

    // TODO: Call API to change password
    showToast("Password changed successfully", "success");
    setCurrentPassword("");
    setNewPassword("");
    setConfirmPassword("");
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Settings</h1>
        <p className="text-slate-400 text-sm">Manage your account preferences</p>
      </div>

      {/* Dark Mode Toggle */}
      <section className="bg-slate-900/70 border border-slate-800 rounded-xl p-6">
        <h2 className="text-xl font-semibold mb-4">Appearance</h2>
        <div className="flex items-center justify-between">
          <div>
            <p className="font-medium">Dark Mode</p>
            <p className="text-sm text-slate-400">Toggle dark mode theme</p>
          </div>
          <button
            onClick={handleDarkModeToggle}
            className={`relative inline-flex h-8 w-14 items-center rounded-full transition-colors ${darkMode ? 'bg-cyan-600' : 'bg-slate-700'
              }`}
          >
            <span
              className={`inline-block h-6 w-6 transform rounded-full bg-white transition-transform ${darkMode ? 'translate-x-7' : 'translate-x-1'
                }`}
            />
          </button>
        </div>
      </section>

      {/* Change Password */}
      <section className="bg-slate-900/70 border border-slate-800 rounded-xl p-6">
        <h2 className="text-xl font-semibold mb-4">Change Password</h2>
        <form onSubmit={handlePasswordChange} className="space-y-4">
          <div>
            <label className="block text-sm font-medium mb-2">Current Password</label>
            <input
              type="password"
              value={currentPassword}
              onChange={(e) => setCurrentPassword(e.target.value)}
              className="w-full px-4 py-2 bg-slate-800 border border-slate-700 rounded-lg focus:outline-none focus:ring-2 focus:ring-cyan-500"
              placeholder="Enter current password"
            />
          </div>

          <div>
            <label className="block text-sm font-medium mb-2">New Password</label>
            <input
              type="password"
              value={newPassword}
              onChange={(e) => setNewPassword(e.target.value)}
              className="w-full px-4 py-2 bg-slate-800 border border-slate-700 rounded-lg focus:outline-none focus:ring-2 focus:ring-cyan-500"
              placeholder="Enter new password (min 8 characters)"
            />
          </div>

          <div>
            <label className="block text-sm font-medium mb-2">Confirm New Password</label>
            <input
              type="password"
              value={confirmPassword}
              onChange={(e) => setConfirmPassword(e.target.value)}
              className="w-full px-4 py-2 bg-slate-800 border border-slate-700 rounded-lg focus:outline-none focus:ring-2 focus:ring-cyan-500"
              placeholder="Confirm new password"
            />
          </div>

          <button
            type="submit"
            className="px-6 py-2 bg-gradient-to-r from-cyan-600 to-green-600 hover:from-cyan-500 hover:to-green-500 text-white rounded-lg font-medium transition-all"
          >
            Update Password
          </button>
        </form>
      </section>

      {/* User Info */}
      <section className="bg-slate-900/70 border border-slate-800 rounded-xl p-6">
        <h2 className="text-xl font-semibold mb-4">Account Information</h2>
        <div className="space-y-3">
          <div>
            <p className="text-sm text-slate-400">Name</p>
            <p className="font-medium">{user?.name || "N/A"}</p>
          </div>
          <div>
            <p className="text-sm text-slate-400">Email</p>
            <p className="font-medium">{user?.email || "N/A"}</p>
          </div>
          <div>
            <p className="text-sm text-slate-400">Role</p>
            <p className="font-medium capitalize">{user?.role || "User"}</p>
          </div>
        </div>
      </section>
    </div>
  );
}
