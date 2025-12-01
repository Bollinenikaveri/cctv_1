import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import {
    fetchSchedules,
    createSchedule,
    deleteSchedule,
    toggleSchedule,
} from "../services/api";
import { toast } from "react-hot-toast";

export default function ScheduledScans() {
    const [isModalOpen, setIsModalOpen] = useState(false);
    const queryClient = useQueryClient();

    const { data: schedulesData, isLoading } = useQuery({
        queryKey: ["schedules"],
        queryFn: fetchSchedules,
        refetchInterval: 30000, // Refresh every 30 seconds
    });

    const deleteMutation = useMutation({
        mutationFn: deleteSchedule,
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ["schedules"] });
            toast.success("Schedule deleted successfully");
        },
        onError: (error: any) => {
            toast.error(error.response?.data?.detail || "Failed to delete schedule");
        },
    });

    const toggleMutation = useMutation({
        mutationFn: toggleSchedule,
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ["schedules"] });
            toast.success("Schedule status updated");
        },
        onError: (error: any) => {
            toast.error(error.response?.data?.detail || "Failed to toggle schedule");
        },
    });

    const schedules = schedulesData?.schedules || [];

    const getFrequencyBadge = (frequency: string) => {
        const colors: Record<string, string> = {
            daily: "bg-blue-900/30 text-blue-400",
            weekly: "bg-purple-900/30 text-purple-400",
            custom: "bg-orange-900/30 text-orange-400",
        };
        return colors[frequency.toLowerCase()] || colors.custom;
    };

    const formatNextRun = (dateString: string) => {
        const date = new Date(dateString);
        const now = new Date();
        const diffMs = date.getTime() - now.getTime();
        const diffHours = Math.floor(diffMs / (1000 * 60 * 60));
        const diffDays = Math.floor(diffHours / 24);

        if (diffDays > 0) return `in ${diffDays} day${diffDays > 1 ? "s" : ""}`;
        if (diffHours > 0) return `in ${diffHours} hour${diffHours > 1 ? "s" : ""}`;
        return "soon";
    };

    return (
        <div className="space-y-6">
            {/* Header */}
            <div className="flex justify-between items-center">
                <div>
                    <h1 className="text-2xl font-bold">Scheduled Scans</h1>
                    <p className="text-slate-400 text-sm">
                        Automate vulnerability scans with custom schedules
                    </p>
                </div>
                <button
                    onClick={() => setIsModalOpen(true)}
                    className="px-4 py-2 bg-blue-600 hover:bg-blue-700 rounded-lg transition flex items-center gap-2"
                >
                    <span>+</span>
                    <span>New Schedule</span>
                </button>
            </div>

            {/* Statistics */}
            <div className="grid grid-cols-1 sm:grid-cols-4 gap-4">
                <div className="bg-slate-900/70 border border-slate-800 rounded-xl p-4">
                    <h3 className="text-sm text-slate-400 mb-1">Total Schedules</h3>
                    <p className="text-3xl font-bold">{schedules.length}</p>
                </div>
                <div className="bg-slate-900/70 border border-slate-800 rounded-xl p-4">
                    <h3 className="text-sm text-slate-400 mb-1">Active</h3>
                    <p className="text-3xl font-bold text-green-400">
                        {schedules.filter((s: any) => s.is_active).length}
                    </p>
                </div>
                <div className="bg-slate-900/70 border border-slate-800 rounded-xl p-4">
                    <h3 className="text-sm text-slate-400 mb-1">Total Runs</h3>
                    <p className="text-3xl font-bold text-blue-400">
                        {schedules.reduce((sum: number, s: any) => sum + (s.total_runs || 0), 0)}
                    </p>
                </div>
                <div className="bg-slate-900/70 border border-slate-800 rounded-xl p-4">
                    <h3 className="text-sm text-slate-400 mb-1">Success Rate</h3>
                    <p className="text-3xl font-bold text-purple-400">
                        {schedules.length > 0
                            ? Math.round(
                                (schedules.reduce((sum: number, s: any) => sum + (s.successful_runs || 0), 0) /
                                    Math.max(
                                        schedules.reduce((sum: number, s: any) => sum + (s.total_runs || 0), 0),
                                        1
                                    )) *
                                100
                            )
                            : 0}
                        %
                    </p>
                </div>
            </div>

            {/* Schedules List */}
            <div className="bg-slate-900/70 border border-slate-800 rounded-xl p-4">
                <h2 className="text-lg font-semibold mb-4">Active Schedules</h2>

                {isLoading ? (
                    <div className="text-center py-8 text-slate-400">Loading schedules...</div>
                ) : schedules.length === 0 ? (
                    <div className="text-center py-8 text-slate-400">
                        No schedules configured. Create your first automated scan!
                    </div>
                ) : (
                    <div className="space-y-3">
                        {schedules.map((schedule: any) => (
                            <div
                                key={schedule.schedule_id}
                                className="border border-slate-800 rounded-lg p-4 hover:border-slate-700 transition"
                            >
                                <div className="flex items-start justify-between">
                                    <div className="flex-1">
                                        <div className="flex items-center gap-3 mb-2">
                                            <h3 className="text-lg font-semibold">{schedule.name}</h3>
                                            <span
                                                className={`px-2 py-1 rounded text-xs font-semibold ${getFrequencyBadge(
                                                    schedule.frequency
                                                )}`}
                                            >
                                                {schedule.frequency}
                                            </span>
                                            {schedule.is_active ? (
                                                <span className="px-2 py-1 bg-green-900/30 text-green-400 rounded text-xs font-semibold">
                                                    Active
                                                </span>
                                            ) : (
                                                <span className="px-2 py-1 bg-gray-900/30 text-gray-400 rounded text-xs font-semibold">
                                                    Paused
                                                </span>
                                            )}
                                        </div>

                                        {schedule.description && (
                                            <p className="text-sm text-slate-400 mb-2">{schedule.description}</p>
                                        )}

                                        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
                                            <div>
                                                <span className="text-slate-500">CRON:</span>
                                                <span className="ml-2 font-mono text-slate-300">
                                                    {schedule.cron_expression}
                                                </span>
                                            </div>
                                            <div>
                                                <span className="text-slate-500">Next Run:</span>
                                                <span className="ml-2 text-blue-400">
                                                    {formatNextRun(schedule.next_run_time)}
                                                </span>
                                            </div>
                                            <div>
                                                <span className="text-slate-500">Total Runs:</span>
                                                <span className="ml-2 text-slate-300">{schedule.total_runs || 0}</span>
                                            </div>
                                            <div>
                                                <span className="text-slate-500">Success:</span>
                                                <span className="ml-2 text-green-400">
                                                    {schedule.successful_runs || 0}
                                                </span>
                                                <span className="text-slate-500"> / </span>
                                                <span className="text-red-400">{schedule.failed_runs || 0} failed</span>
                                            </div>
                                        </div>

                                        <div className="mt-2 text-xs text-slate-500">
                                            <span>Targets: </span>
                                            <span className="text-slate-400">
                                                {schedule.target_ip_ranges?.join(", ") || "N/A"}
                                            </span>
                                        </div>
                                    </div>

                                    <div className="flex gap-2 ml-4">
                                        <button
                                            onClick={() => toggleMutation.mutate(schedule.schedule_id)}
                                            className={`px-3 py-1 rounded text-sm transition ${schedule.is_active
                                                    ? "bg-orange-900/30 text-orange-400 hover:bg-orange-900/50"
                                                    : "bg-green-900/30 text-green-400 hover:bg-green-900/50"
                                                }`}
                                            disabled={toggleMutation.isPending}
                                        >
                                            {schedule.is_active ? "Pause" : "Resume"}
                                        </button>
                                        <button
                                            onClick={() => {
                                                if (confirm("Are you sure you want to delete this schedule?")) {
                                                    deleteMutation.mutate(schedule.schedule_id);
                                                }
                                            }}
                                            className="px-3 py-1 bg-red-900/30 text-red-400 hover:bg-red-900/50 rounded text-sm transition"
                                            disabled={deleteMutation.isPending}
                                        >
                                            Delete
                                        </button>
                                    </div>
                                </div>
                            </div>
                        ))}
                    </div>
                )}
            </div>

            {/* Create Schedule Modal */}
            {isModalOpen && (
                <CreateScheduleModal
                    onClose={() => setIsModalOpen(false)}
                    onSuccess={() => {
                        setIsModalOpen(false);
                        queryClient.invalidateQueries({ queryKey: ["schedules"] });
                    }}
                />
            )}
        </div>
    );
}

// Create Schedule Modal Component
function CreateScheduleModal({ onClose, onSuccess }: any) {
    const [formData, setFormData] = useState({
        name: "",
        description: "",
        frequency: "daily",
        cron_expression: "0 2 * * *", // Daily at 2 AM
        target_ip_ranges: [""],
        camera_models: [],
        ports: [22, 23, 80, 443, 554, 8000, 8080, 8899],
        protocols: ["HTTP", "RTSP", "ONVIF", "SSH"],
    });

    const createMutation = useMutation({
        mutationFn: createSchedule,
        onSuccess: () => {
            toast.success("Schedule created successfully");
            onSuccess();
        },
        onError: (error: any) => {
            toast.error(error.response?.data?.detail || "Failed to create schedule");
        },
    });

    const frequencyPresets: Record<string, string> = {
        daily: "0 2 * * *", // Daily at 2 AM
        weekly: "0 3 * * 1", // Weekly on Monday at 3 AM
        "every-6h": "0 */6 * * *", // Every 6 hours
        "every-12h": "0 */12 * * *", // Every 12 hours
    };

    const handleFrequencyChange = (freq: string) => {
        setFormData({
            ...formData,
            frequency: freq,
            cron_expression: frequencyPresets[freq] || formData.cron_expression,
        });
    };

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        createMutation.mutate({
            ...formData,
            target_ip_ranges: formData.target_ip_ranges.filter((ip) => ip.trim()),
        });
    };

    return (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
            <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 max-w-2xl w-full max-h-[90vh] overflow-y-auto">
                <h2 className="text-2xl font-bold mb-4">Create Scheduled Scan</h2>

                <form onSubmit={handleSubmit} className="space-y-4">
                    <div>
                        <label className="block text-sm font-medium mb-2">Schedule Name *</label>
                        <input
                            type="text"
                            value={formData.name}
                            onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                            className="w-full bg-slate-800 border border-slate-700 rounded-lg px-4 py-2"
                            placeholder="e.g., Daily CCTV Scan"
                            required
                        />
                    </div>

                    <div>
                        <label className="block text-sm font-medium mb-2">Description</label>
                        <textarea
                            value={formData.description}
                            onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                            className="w-full bg-slate-800 border border-slate-700 rounded-lg px-4 py-2"
                            placeholder="Optional description"
                            rows={2}
                        />
                    </div>

                    <div>
                        <label className="block text-sm font-medium mb-2">Frequency *</label>
                        <select
                            value={formData.frequency}
                            onChange={(e) => handleFrequencyChange(e.target.value)}
                            className="w-full bg-slate-800 border border-slate-700 rounded-lg px-4 py-2"
                        >
                            <option value="daily">Daily (2 AM)</option>
                            <option value="weekly">Weekly (Monday 3 AM)</option>
                            <option value="every-6h">Every 6 Hours</option>
                            <option value="every-12h">Every 12 Hours</option>
                            <option value="custom">Custom CRON</option>
                        </select>
                    </div>

                    {formData.frequency === "custom" && (
                        <div>
                            <label className="block text-sm font-medium mb-2">CRON Expression *</label>
                            <input
                                type="text"
                                value={formData.cron_expression}
                                onChange={(e) => setFormData({ ...formData, cron_expression: e.target.value })}
                                className="w-full bg-slate-800 border border-slate-700 rounded-lg px-4 py-2 font-mono"
                                placeholder="0 2 * * *"
                                required
                            />
                            <p className="text-xs text-slate-500 mt-1">
                                Format: minute hour day month weekday (e.g., "0 2 * * *" = daily at 2 AM)
                            </p>
                        </div>
                    )}

                    <div>
                        <label className="block text-sm font-medium mb-2">Target IP Ranges *</label>
                        {formData.target_ip_ranges.map((range, idx) => (
                            <div key={idx} className="flex gap-2 mb-2">
                                <input
                                    type="text"
                                    value={range}
                                    onChange={(e) => {
                                        const newRanges = [...formData.target_ip_ranges];
                                        newRanges[idx] = e.target.value;
                                        setFormData({ ...formData, target_ip_ranges: newRanges });
                                    }}
                                    className="flex-1 bg-slate-800 border border-slate-700 rounded-lg px-4 py-2"
                                    placeholder="e.g., 192.168.1.1-192.168.1.254"
                                    required
                                />
                                {idx > 0 && (
                                    <button
                                        type="button"
                                        onClick={() => {
                                            const newRanges = formData.target_ip_ranges.filter((_, i) => i !== idx);
                                            setFormData({ ...formData, target_ip_ranges: newRanges });
                                        }}
                                        className="px-3 py-2 bg-red-900/30 text-red-400 rounded-lg"
                                    >
                                        Remove
                                    </button>
                                )}
                            </div>
                        ))}
                        <button
                            type="button"
                            onClick={() =>
                                setFormData({ ...formData, target_ip_ranges: [...formData.target_ip_ranges, ""] })
                            }
                            className="text-sm text-blue-400 hover:text-blue-300"
                        >
                            + Add IP Range
                        </button>
                    </div>

                    <div className="flex gap-4 pt-4">
                        <button
                            type="button"
                            onClick={onClose}
                            className="flex-1 px-4 py-2 bg-slate-800 hover:bg-slate-700 rounded-lg transition"
                        >
                            Cancel
                        </button>
                        <button
                            type="submit"
                            disabled={createMutation.isPending}
                            className="flex-1 px-4 py-2 bg-blue-600 hover:bg-blue-700 rounded-lg transition disabled:opacity-50"
                        >
                            {createMutation.isPending ? "Creating..." : "Create Schedule"}
                        </button>
                    </div>
                </form>
            </div>
        </div>
    );
}
