import { useState } from "react";

interface Props {
    isOpen: boolean;
    onClose: () => void;
    onSubmit: (ips: string[]) => void;
}

export default function RunScanModal({ isOpen, onClose, onSubmit }: Props) {
    const [ipInput, setIpInput] = useState("");
    const [fileMode, setFileMode] = useState(false);

    if (!isOpen) return null;

    const handleSubmit = () => {
        if (!ipInput.trim()) {
            alert("Please enter at least one IP address");
            return;
        }

        // Parse IPs - support comma-separated or newline-separated
        const ips = ipInput
            .split(/[,\n]/)
            .map(ip => ip.trim())
            .filter(ip => ip.length > 0);

        if (ips.length === 0) {
            alert("Please enter valid IP addresses");
            return;
        }

        onSubmit(ips);
        setIpInput("");
        setFileMode(false);
        onClose();
    };

    const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
        const file = e.target.files?.[0];
        if (!file) return;

        const reader = new FileReader();
        reader.onload = (event) => {
            const text = event.target?.result as string;
            setIpInput(text);
        };
        reader.readAsText(file);
    };

    return (
        <div
            className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-[100] p-4 min-h-screen"
            onClick={onClose}
        >
            <div
                className="bg-slate-900 border border-slate-800 rounded-xl p-6 max-w-lg w-full shadow-2xl my-auto"
                onClick={(e) => e.stopPropagation()}
            >
                <div className="flex justify-between items-center mb-4">
                    <h2 className="text-xl font-bold">Run Network Scan</h2>
                    <button
                        onClick={onClose}
                        className="text-slate-400 hover:text-white text-2xl leading-none w-8 h-8 flex items-center justify-center rounded hover:bg-slate-800 transition"
                    >
                        ×
                    </button>
                </div>

                <div className="space-y-4">
                    <div className="flex gap-2 mb-2">
                        <button
                            onClick={() => setFileMode(false)}
                            className={`px-3 py-1 rounded text-sm ${!fileMode ? 'bg-emerald-500/20 text-emerald-300' : 'bg-slate-800 text-slate-400'}`}
                        >
                            Manual Input
                        </button>
                        <button
                            onClick={() => setFileMode(true)}
                            className={`px-3 py-1 rounded text-sm ${fileMode ? 'bg-emerald-500/20 text-emerald-300' : 'bg-slate-800 text-slate-400'}`}
                        >
                            Upload File
                        </button>
                    </div>

                    {!fileMode ? (
                        <div>
                            <label className="block text-sm font-medium mb-2">
                                IP Address(es)
                            </label>
                            <textarea
                                value={ipInput}
                                onChange={(e) => setIpInput(e.target.value)}
                                placeholder="Enter IPs (comma or newline separated)&#10;Example:&#10;192.168.1.100&#10;192.168.1.101, 192.168.1.102"
                                className="w-full px-3 py-2 bg-slate-800 border border-slate-700 rounded-lg focus:outline-none focus:ring-2 focus:ring-emerald-500 text-sm font-mono"
                                rows={6}
                            />
                            <p className="text-xs text-slate-500 mt-1">
                                Enter single or multiple IPs separated by commas or newlines
                            </p>
                        </div>
                    ) : (
                        <div>
                            <label className="block text-sm font-medium mb-2">
                                Upload IP List (TXT/CSV)
                            </label>
                            <input
                                type="file"
                                accept=".txt,.csv"
                                onChange={handleFileUpload}
                                className="w-full px-3 py-2 bg-slate-800 border border-slate-700 rounded-lg text-sm"
                            />
                            <p className="text-xs text-slate-500 mt-1">
                                Upload a text or CSV file containing IP addresses
                            </p>
                            {ipInput && (
                                <div className="mt-2 p-2 bg-slate-800 rounded text-xs font-mono max-h-32 overflow-y-auto">
                                    {ipInput}
                                </div>
                            )}
                        </div>
                    )}

                    <div className="flex gap-3 justify-end pt-2">
                        <button
                            onClick={onClose}
                            className="px-4 py-2 bg-slate-800 hover:bg-slate-700 rounded-lg transition text-sm"
                        >
                            Cancel
                        </button>
                        <button
                            onClick={handleSubmit}
                            className="px-4 py-2 bg-emerald-500/20 text-emerald-200 rounded-lg border border-emerald-500/40 hover:bg-emerald-500/30 transition text-sm font-medium"
                        >
                            Start Scan
                        </button>
                    </div>
                </div>
            </div>
        </div>
    );
}
