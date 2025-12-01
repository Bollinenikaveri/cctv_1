import { useState } from "react";

interface Props {
    onSearch: (model: string, location: string) => void;
    isLoading?: boolean;
}

export default function ShodanSearchBar({ onSearch, isLoading }: Props) {
    const [model, setModel] = useState("");
    const [location, setLocation] = useState("");

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        onSearch(model, location);
    };

    return (
        <div className="bg-slate-900/70 border border-slate-800 rounded-xl p-4 mb-6">
            <h3 className="text-sm font-semibold text-slate-300 mb-3">Search Global Devices</h3>
            <form onSubmit={handleSubmit} className="grid grid-cols-1 md:grid-cols-3 gap-3">
                <div>
                    <label className="block text-xs text-slate-400 mb-1">CCTV Model</label>
                    <input
                        type="text"
                        value={model}
                        onChange={(e) => setModel(e.target.value)}
                        placeholder="e.g., Hikvision, Dahua, Axis"
                        className="w-full px-3 py-2 bg-slate-800 border border-slate-700 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
                    />
                </div>
                <div>
                    <label className="block text-xs text-slate-400 mb-1">Location (City/Country)</label>
                    <input
                        type="text"
                        value={location}
                        onChange={(e) => setLocation(e.target.value)}
                        placeholder="e.g., Mumbai, India"
                        className="w-full px-3 py-2 bg-slate-800 border border-slate-700 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
                    />
                </div>
                <div className="flex items-end">
                    <button
                        type="submit"
                        disabled={isLoading}
                        className="w-full bg-emerald-500/20 text-emerald-200 px-4 py-2 rounded-lg border border-emerald-500/40 hover:bg-emerald-500/30 transition-colors disabled:opacity-50 disabled:cursor-not-allowed text-sm font-medium"
                    >
                        {isLoading ? "Searching..." : "Search Shodan"}
                    </button>
                </div>
            </form>
            <p className="text-xs text-slate-500 mt-2">
                Search for exposed CCTV/DVR devices using Shodan's global database
            </p>
        </div>
    );
}
