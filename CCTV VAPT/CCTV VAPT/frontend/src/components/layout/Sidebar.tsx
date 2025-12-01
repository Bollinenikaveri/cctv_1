import { NavLink } from "react-router-dom";
import { DashboardIcon, SettingsIcon, GlobeIcon, BrainIcon, CalendarIcon } from "../../assets/icons";

const navItems = [
  { label: "Dashboard", path: "/", icon: DashboardIcon },
  { label: "Global Radar", path: "/global-radar", icon: GlobeIcon },
  { label: "Scheduled Scans", path: "/scheduled-scans", icon: CalendarIcon },
  { label: "Risk Management", path: "/ml", icon: BrainIcon },
  { label: "Settings", path: "/settings", icon: SettingsIcon },
];

export default function Sidebar() {
  return (
    <aside className="fixed top-0 left-0 h-screen w-64 bg-slate-950 border-r border-slate-900 hidden lg:flex flex-col z-40">
      <div className="px-6 py-6 border-b border-slate-900">
        <h1 className="text-xl font-bold bg-gradient-to-r from-cyan-400 to-green-400 bg-clip-text text-transparent">
          Cyber Sankalp
        </h1>
        <p className="text-slate-500 text-xs mt-1">CCTV VAPT Platform</p>
      </div>

      <nav className="flex-1 px-4 py-6 space-y-2 overflow-y-auto">
        {navItems.map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.path}
              to={item.path}
              className={({ isActive }) =>
                `flex items-center gap-3 px-4 py-3 rounded-lg transition-colors ${isActive
                  ? "bg-gradient-to-r from-cyan-500/20 to-green-500/20 text-cyan-400 border border-cyan-500/30"
                  : "text-slate-400 hover:bg-slate-900 hover:text-white"
                }`
              }
            >
              <Icon />
              <span className="font-medium">{item.label}</span>
            </NavLink>
          );
        })}
      </nav>
    </aside>
  );
}
