import { useState } from "react";

type AddDeviceModalProps = {
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
};

export default function AddDeviceModal({ isOpen, onClose, onSuccess }: AddDeviceModalProps) {
    const [formData, setFormData] = useState({
        ip_address: "",
        port: "",
        protocol: "tcp",
        country: "",
        city: "",
        latitude: "",
        longitude: "",
        product: "",
        version: "",
        vulnerabilities: "",
        vuln_count: "0",
        tags: "",
        is_honeypot: "No",
    });
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setLoading(true);
        setError("");

        try {
            const response = await fetch("/api/v1/details/add", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    ...formData,
                    port: parseInt(formData.port),
                    vuln_count: parseInt(formData.vuln_count),
                    latitude: formData.latitude ? parseFloat(formData.latitude) : null,
                    longitude: formData.longitude ? parseFloat(formData.longitude) : null,
                }),
            });

            const data = await response.json();

            if (data.success) {
                onSuccess();
                onClose();
                // Reset form
                setFormData({
                    ip_address: "",
                    port: "",
                    protocol: "tcp",
                    country: "",
                    city: "",
                    latitude: "",
                    longitude: "",
                    product: "",
                    version: "",
                    vulnerabilities: "",
                    vuln_count: "0",
                    tags: "",
                    is_honeypot: "No",
                });
            } else {
                setError(data.error || "Failed to add device");
            }
        } catch (err) {
            setError("Network error. Please try again.");
        } finally {
            setLoading(false);
        }
    };

    if (!isOpen) return null;

    return (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
            <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 max-w-2xl w-full max-h-[90vh] overflow-y-auto">
                <div className="flex justify-between items-center mb-4">
                    <h2 className="text-xl font-semibold">Add New Device</h2>
                    <button
                        onClick={onClose}
                        className="text-gray-400 hover:text-white transition"
                    >
                        ✕
                    </button>
                </div>

                {error && (
                    <div className="bg-red-500/10 border border-red-500 text-red-500 px-4 py-2 rounded mb-4">
                        {error}
                    </div>
                )}

                <form onSubmit={handleSubmit} className="space-y-4">
                    <div className="grid grid-cols-2 gap-4">
                        <div>
                            <label className="block text-sm font-medium mb-1">
                                IP Address <span className="text-red-500">*</span>
                            </label>
                            <input
                                type="text"
                                required
                                value={formData.ip_address}
                                onChange={(e) => setFormData({ ...formData, ip_address: e.target.value })}
                                className="w-full bg-slate-800 border border-slate-700 rounded px-3 py-2 focus:outline-none focus:border-blue-500"
                                placeholder="192.168.1.100"
                            />
                        </div>

                        <div>
                            <label className="block text-sm font-medium mb-1">
                                Port <span className="text-red-500">*</span>
                            </label>
                            <input
                                type="number"
                                required
                                value={formData.port}
                                onChange={(e) => setFormData({ ...formData, port: e.target.value })}
                                className="w-full bg-slate-800 border border-slate-700 rounded px-3 py-2 focus:outline-none focus:border-blue-500"
                                placeholder="8080"
                            />
                        </div>

                        <div>
                            <label className="block text-sm font-medium mb-1">Protocol</label>
                            <select
                                value={formData.protocol}
                                onChange={(e) => setFormData({ ...formData, protocol: e.target.value })}
                                className="w-full bg-slate-800 border border-slate-700 rounded px-3 py-2 focus:outline-none focus:border-blue-500"
                            >
                                <option value="tcp">TCP</option>
                                <option value="udp">UDP</option>
                                <option value="http">HTTP</option>
                                <option value="https">HTTPS</option>
                            </select>
                        </div>

                        <div>
                            <label className="block text-sm font-medium mb-1">Vulnerability Count</label>
                            <input
                                type="number"
                                value={formData.vuln_count}
                                onChange={(e) => setFormData({ ...formData, vuln_count: e.target.value })}
                                className="w-full bg-slate-800 border border-slate-700 rounded px-3 py-2 focus:outline-none focus:border-blue-500"
                                placeholder="0"
                            />
                        </div>

                        <div>
                            <label className="block text-sm font-medium mb-1">Country</label>
                            <input
                                type="text"
                                value={formData.country}
                                onChange={(e) => setFormData({ ...formData, country: e.target.value })}
                                className="w-full bg-slate-800 border border-slate-700 rounded px-3 py-2 focus:outline-none focus:border-blue-500"
                                placeholder="United States"
                            />
                        </div>

                        <div>
                            <label className="block text-sm font-medium mb-1">City</label>
                            <input
                                type="text"
                                value={formData.city}
                                onChange={(e) => setFormData({ ...formData, city: e.target.value })}
                                className="w-full bg-slate-800 border border-slate-700 rounded px-3 py-2 focus:outline-none focus:border-blue-500"
                                placeholder="New York"
                            />
                        </div>

                        <div>
                            <label className="block text-sm font-medium mb-1">Latitude</label>
                            <input
                                type="number"
                                step="any"
                                value={formData.latitude}
                                onChange={(e) => setFormData({ ...formData, latitude: e.target.value })}
                                className="w-full bg-slate-800 border border-slate-700 rounded px-3 py-2 focus:outline-none focus:border-blue-500"
                                placeholder="40.7128"
                            />
                        </div>

                        <div>
                            <label className="block text-sm font-medium mb-1">Longitude</label>
                            <input
                                type="number"
                                step="any"
                                value={formData.longitude}
                                onChange={(e) => setFormData({ ...formData, longitude: e.target.value })}
                                className="w-full bg-slate-800 border border-slate-700 rounded px-3 py-2 focus:outline-none focus:border-blue-500"
                                placeholder="-74.0060"
                            />
                        </div>

                        <div>
                            <label className="block text-sm font-medium mb-1">Product</label>
                            <input
                                type="text"
                                value={formData.product}
                                onChange={(e) => setFormData({ ...formData, product: e.target.value })}
                                className="w-full bg-slate-800 border border-slate-700 rounded px-3 py-2 focus:outline-none focus:border-blue-500"
                                placeholder="Hikvision DS-2CD2042WD-I"
                            />
                        </div>

                        <div>
                            <label className="block text-sm font-medium mb-1">Version</label>
                            <input
                                type="text"
                                value={formData.version}
                                onChange={(e) => setFormData({ ...formData, version: e.target.value })}
                                className="w-full bg-slate-800 border border-slate-700 rounded px-3 py-2 focus:outline-none focus:border-blue-500"
                                placeholder="5.5.82"
                            />
                        </div>

                        <div>
                            <label className="block text-sm font-medium mb-1">Tags</label>
                            <input
                                type="text"
                                value={formData.tags}
                                onChange={(e) => setFormData({ ...formData, tags: e.target.value })}
                                className="w-full bg-slate-800 border border-slate-700 rounded px-3 py-2 focus:outline-none focus:border-blue-500"
                                placeholder="camera, cloud"
                            />
                        </div>

                        <div>
                            <label className="block text-sm font-medium mb-1">Is Honeypot?</label>
                            <select
                                value={formData.is_honeypot}
                                onChange={(e) => setFormData({ ...formData, is_honeypot: e.target.value })}
                                className="w-full bg-slate-800 border border-slate-700 rounded px-3 py-2 focus:outline-none focus:border-blue-500"
                            >
                                <option value="No">No</option>
                                <option value="Yes">Yes</option>
                            </select>
                        </div>
                    </div>

                    <div>
                        <label className="block text-sm font-medium mb-1">Vulnerabilities (CVEs)</label>
                        <textarea
                            value={formData.vulnerabilities}
                            onChange={(e) => setFormData({ ...formData, vulnerabilities: e.target.value })}
                            className="w-full bg-slate-800 border border-slate-700 rounded px-3 py-2 focus:outline-none focus:border-blue-500"
                            placeholder="CVE-2021-3300, CVE-2021-3301"
                            rows={3}
                        />
                    </div>

                    <div className="flex gap-3 justify-end pt-4">
                        <button
                            type="button"
                            onClick={onClose}
                            className="px-4 py-2 bg-slate-800 hover:bg-slate-700 rounded transition"
                        >
                            Cancel
                        </button>
                        <button
                            type="submit"
                            disabled={loading}
                            className="px-4 py-2 bg-blue-600 hover:bg-blue-700 rounded transition disabled:opacity-50"
                        >
                            {loading ? "Adding..." : "Add Device"}
                        </button>
                    </div>
                </form>
            </div>
        </div>
    );
}
