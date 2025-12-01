import { useState, useEffect } from "react";
import { connectToScanStatus } from "../../services/api";

interface ScanStatusPanelProps {
    scanId: string;
    onComplete?: () => void;
}

export default function ScanStatusPanel({ scanId, onComplete }: ScanStatusPanelProps) {
    const [status, setStatus] = useState<any>(null);
    const [events, setEvents] = useState<any[]>([]);
    const [isConnected, setIsConnected] = useState(false);

    useEffect(() => {
        // Connect to WebSocket for real-time updates
        const connection = connectToScanStatus(scanId, (event) => {
            console.log("Scan event received:", event);

            if (event.event_type === "initial_status") {
                setStatus(event.data);
                setEvents(event.data.events || []);
                setIsConnected(true);
            } else if (event.event_type === "status_update") {
                setStatus(event.data);
            } else {
                // Add new event to the list
                setEvents((prev) => [...prev, event]);

                // Update status based on event type
                if (event.event_type === "scan_started") {
                    setStatus((prev: any) => ({ ...prev, status: "running" }));
                } else if (event.event_type === "scan_completed") {
                    setStatus((prev: any) => ({ ...prev, status: "completed", progress_percentage: 100 }));
                    if (onComplete) onComplete();
                } else if (event.event_type === "scan_failed") {
                    setStatus((prev: any) => ({ ...prev, status: "failed" }));
                } else if (event.data?.progress_percentage !== undefined) {
                    setStatus((prev: any) => ({
                        ...prev,
                        progress_percentage: event.data.progress_percentage,
                    }));
                }
            }
        });

        return () => {
            connection.close();
        };
    }, [scanId, onComplete]);

    if (!status) {
        return (
            <div className="bg-slate-900/70 border border-slate-800 rounded-xl p-4">
                <div className="flex items-center gap-3">
                    <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-blue-500"></div>
                    <span className="text-slate-400">Connecting to scan status...</span>
                </div>
            </div>
        );
    }

    const getStatusColor = (status: string) => {
        switch (status) {
            case "running":
                return "text-blue-400";
            case "completed":
                return "text-green-400";
            case "failed":
                return "text-red-400";
            case "queued":
                return "text-yellow-400";
            default:
                return "text-slate-400";
        }
    };

    const getStatusIcon = (status: string) => {
        switch (status) {
            case "running":
                return "⚡";
            case "completed":
                return "✅";
            case "failed":
                return "❌";
            case "queued":
                return "⏳";
            default:
                return "🔵";
        }
    };

    const progress = status.progress_percentage || 0;

    return (
        <div className="bg-slate-900/70 border border-slate-800 rounded-xl p-4 space-y-4">
            {/* Header */}
            <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                    <span className="text-2xl">{getStatusIcon(status.status)}</span>
                    <div>
                        <h3 className="text-lg font-semibold">Scan Status</h3>
                        <p className={`text-sm ${getStatusColor(status.status)}`}>
                            {status.status?.toUpperCase()}
                            {isConnected && (
                                <span className="ml-2 text-xs text-green-400">● Live</span>
                            )}
                        </p>
                    </div>
                </div>
                <div className="text-right">
                    <p className="text-2xl font-bold">{progress}%</p>
                    <p className="text-xs text-slate-500">Progress</p>
                </div>
            </div>

            {/* Progress Bar */}
            <div className="w-full bg-slate-800 rounded-full h-3 overflow-hidden">
                <div
                    className={`h-full transition-all duration-500 ${status.status === "completed"
                        ? "bg-green-500"
                        : status.status === "failed"
                            ? "bg-red-500"
                            : "bg-blue-500"
                        }`}
                    style={{ width: `${progress}%` }}
                />
            </div>

            {/* Current Task */}
            {status.current_task && (
                <div className="bg-slate-800/50 rounded-lg p-3">
                    <p className="text-xs text-slate-500 mb-1">Current Task</p>
                    <p className="text-sm text-slate-300">{status.current_task}</p>
                </div>
            )}

            {/* Metrics */}
            <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                <div className="bg-slate-800/50 rounded-lg p-3">
                    <p className="text-xs text-slate-500 mb-1">Devices</p>
                    <p className="text-lg font-semibold">
                        {status.devices_scanned || 0} / {status.total_devices || 0}
                    </p>
                </div>
                <div className="bg-slate-800/50 rounded-lg p-3">
                    <p className="text-xs text-slate-500 mb-1">Vulnerabilities</p>
                    <p className="text-lg font-semibold text-orange-400">
                        {status.vulnerabilities_found || 0}
                    </p>
                </div>
                <div className="bg-slate-800/50 rounded-lg p-3">
                    <p className="text-xs text-slate-500 mb-1">Critical</p>
                    <p className="text-lg font-semibold text-red-400">
                        {status.critical_findings || 0}
                    </p>
                </div>
                <div className="bg-slate-800/50 rounded-lg p-3">
                    <p className="text-xs text-slate-500 mb-1">ETA</p>
                    <p className="text-lg font-semibold text-blue-400">
                        {status.eta_seconds
                            ? `${Math.floor(status.eta_seconds / 60)}m`
                            : "Calculating..."}
                    </p>
                </div>
            </div>

            {/* Event Feed */}
            <div>
                <h4 className="text-sm font-semibold mb-2 flex items-center gap-2">
                    <span>Live Event Feed</span>
                    <span className="text-xs text-slate-500">
                        ({events.length} events)
                    </span>
                </h4>
                <div className="bg-slate-800/50 rounded-lg p-3 max-h-64 overflow-y-auto space-y-2">
                    {events.length === 0 ? (
                        <p className="text-sm text-slate-500">No events yet...</p>
                    ) : (
                        events
                            .slice()
                            .reverse()
                            .map((event, idx) => (
                                <div
                                    key={idx}
                                    className="border-l-2 border-blue-500 pl-3 py-1 text-sm"
                                >
                                    <div className="flex items-center justify-between">
                                        <span className="text-slate-300">{event.message}</span>
                                        <span className="text-xs text-slate-500">
                                            {new Date(event.timestamp).toLocaleTimeString()}
                                        </span>
                                    </div>
                                    {event.data && Object.keys(event.data).length > 0 && (
                                        <div className="text-xs text-slate-500 mt-1">
                                            {JSON.stringify(event.data, null, 2)}
                                        </div>
                                    )}
                                </div>
                            ))
                    )}
                </div>
            </div>

            {/* Error Message */}
            {status.error_message && (
                <div className="bg-red-900/20 border border-red-800 rounded-lg p-3">
                    <p className="text-sm text-red-400 font-semibold mb-1">Error</p>
                    <p className="text-sm text-red-300">{status.error_message}</p>
                </div>
            )}
        </div>
    );
}
