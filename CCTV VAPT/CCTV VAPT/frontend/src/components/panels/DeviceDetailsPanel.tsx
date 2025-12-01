import { useState } from 'react';

interface DeviceDetailsPanelProps {
    device: any;
}

export default function DeviceDetailsPanel({ device }: DeviceDetailsPanelProps) {
    const [activeTab, setActiveTab] = useState<'identity' | 'security' | 'attack' | 'mitigations'>('identity');

    if (!device) {
        return (
            <div className="bg-gray-800 rounded-lg p-6">
                <p className="text-gray-400">No device selected</p>
            </div>
        );
    }

    return (
        <div className="bg-gray-800 rounded-lg overflow-hidden">
            {/* Tabs */}
            <div className="flex border-b border-gray-700">
                {[
                    { id: 'identity', label: 'Device Identity', icon: '📱' },
                    { id: 'security', label: 'Security Status', icon: '🔒' },
                    { id: 'attack', label: 'Attack Path', icon: '🎯' },
                    { id: 'mitigations', label: 'Mitigations', icon: '🛡️' },
                ].map((tab) => (
                    <button
                        key={tab.id}
                        onClick={() => setActiveTab(tab.id as any)}
                        className={`flex-1 px-4 py-3 text-sm font-medium transition ${activeTab === tab.id
                                ? 'bg-blue-600 text-white'
                                : 'text-gray-400 hover:bg-gray-700 hover:text-white'
                            }`}
                    >
                        <span className="mr-2">{tab.icon}</span>
                        {tab.label}
                    </button>
                ))}
            </div>

            {/* Content */}
            <div className="p-6">
                {activeTab === 'identity' && (
                    <div className="space-y-4">
                        <h3 className="text-lg font-semibold mb-4">Device Identity</h3>
                        <div className="grid grid-cols-2 gap-4">
                            <InfoField label="IP Address" value={device.ip_address} />
                            <InfoField label="MAC Address" value={device.mac_address || 'N/A'} />
                            <InfoField label="Hostname" value={device.hostname} />
                            <InfoField label="Device Type" value={device.device_type} />
                            <InfoField label="Manufacturer" value={device.manufacturer || device.vendor} />
                            <InfoField label="Model" value={device.model || 'Unknown'} />
                            <InfoField label="Serial Number" value={device.serial_number || 'N/A'} />
                            <InfoField label="Firmware Version" value={device.firmware_version || device.version} />
                            <InfoField label="Open Ports" value={device.open_ports_count} />
                            <InfoField label="OS Guess" value={device.os_guess} />
                        </div>

                        {/* Ports List */}
                        <div className="mt-6">
                            <h4 className="text-sm font-semibold mb-2">Open Ports</h4>
                            <div className="bg-gray-900 rounded p-3 max-h-40 overflow-y-auto">
                                {device.ports
                                    ?.filter((p: any) => p.state === 'open')
                                    .map((port: any, idx: number) => (
                                        <div key={idx} className="flex justify-between py-1 text-sm">
                                            <span className="text-green-400">{port.port}/{port.protocol}</span>
                                            <span className="text-gray-400">{port.service}</span>
                                            <span className="text-gray-500">{port.product || 'Unknown'}</span>
                                        </div>
                                    )) || <p className="text-gray-500 text-sm">No open ports</p>}
                            </div>
                        </div>
                    </div>
                )}

                {activeTab === 'security' && (
                    <div className="space-y-4">
                        <h3 className="text-lg font-semibold mb-4">Security Analysis</h3>

                        {/* Risk Score */}
                        <div className="bg-gray-900 rounded-lg p-4">
                            <div className="flex items-center justify-between mb-2">
                                <span className="text-sm text-gray-400">Risk Score</span>
                                <span className={`text-2xl font-bold ${device.risk_score >= 70 ? 'text-red-500' :
                                        device.risk_score >= 40 ? 'text-orange-500' : 'text-green-500'
                                    }`}>
                                    {device.risk_score}/100
                                </span>
                            </div>
                            <div className="w-full bg-gray-700 rounded-full h-2">
                                <div
                                    className={`h-2 rounded-full ${device.risk_score >= 70 ? 'bg-red-500' :
                                            device.risk_score >= 40 ? 'bg-orange-500' : 'bg-green-500'
                                        }`}
                                    style={{ width: `${device.risk_score}%` }}
                                />
                            </div>
                        </div>

                        {/* Vulnerabilities */}
                        <div>
                            <h4 className="text-sm font-semibold mb-2">Vulnerabilities ({device.vuln_count})</h4>
                            {device.vulnerabilities?.length > 0 ? (
                                <div className="space-y-2 max-h-60 overflow-y-auto">
                                    {device.vulnerabilities.map((vuln: any, idx: number) => (
                                        <div key={idx} className="bg-gray-900 rounded p-3">
                                            <div className="flex items-start justify-between">
                                                <div className="flex-1">
                                                    <div className="flex items-center gap-2 mb-1">
                                                        <span className="text-blue-400 font-mono text-sm">{vuln.cve_id}</span>
                                                        <span className={`px-2 py-1 rounded text-xs ${vuln.severity === 'critical' ? 'bg-red-900 text-red-200' :
                                                                vuln.severity === 'high' ? 'bg-orange-900 text-orange-200' :
                                                                    'bg-yellow-900 text-yellow-200'
                                                            }`}>
                                                            {vuln.severity?.toUpperCase()}
                                                        </span>
                                                    </div>
                                                    <p className="text-sm text-gray-300">{vuln.description}</p>
                                                </div>
                                                <span className="text-sm font-semibold">{vuln.cvss_score}</span>
                                            </div>
                                        </div>
                                    ))}
                                </div>
                            ) : (
                                <div className="bg-green-900/20 border border-green-500/30 rounded p-3">
                                    <p className="text-green-400 text-sm">✓ No known vulnerabilities detected</p>
                                </div>
                            )}
                        </div>

                        {/* Protocol Status */}
                        <div className="grid grid-cols-2 gap-4">
                            <div className="bg-gray-900 rounded p-3">
                                <h4 className="text-xs text-gray-400 mb-1">RTSP Status</h4>
                                <p className={`text-sm font-semibold ${device.rtsp?.rtsp_accessible ? 'text-red-400' : 'text-gray-500'
                                    }`}>
                                    {device.rtsp?.rtsp_accessible ? '🔓 Accessible' : 'Not Detected'}
                                </p>
                            </div>
                            <div className="bg-gray-900 rounded p-3">
                                <h4 className="text-xs text-gray-400 mb-1">ONVIF Status</h4>
                                <p className={`text-sm font-semibold ${device.onvif?.onvif_enabled ? 'text-green-400' : 'text-gray-500'
                                    }`}>
                                    {device.onvif?.onvif_enabled ? '✓ Enabled' : 'Not Detected'}
                                </p>
                            </div>
                        </div>
                    </div>
                )}

                {activeTab === 'attack' && (
                    <div className="space-y-4">
                        <h3 className="text-lg font-semibold mb-4">Attack Path Simulation</h3>
                        <p className="text-sm text-gray-400 mb-4">
                            Simulated attack chain based on discovered vulnerabilities and misconfigurations
                        </p>

                        <div className="space-y-3">
                            {device.attack_path?.map((step: any, idx: number) => (
                                <div
                                    key={idx}
                                    className={`border-l-4 pl-4 py-2 ${step.detected ? 'border-red-500' : 'border-gray-600'
                                        }`}
                                >
                                    <div className="flex items-start justify-between mb-1">
                                        <div className="flex items-center gap-2">
                                            <span className="text-xs font-mono text-gray-500">Step {step.step}</span>
                                            <span className="font-semibold">{step.phase}</span>
                                            {step.detected && <span className="text-red-400 text-xs">⚠ Possible</span>}
                                        </div>
                                        <span className={`text-xs px-2 py-1 rounded ${step.difficulty === 'Easy' ? 'bg-green-900 text-green-300' :
                                                step.difficulty === 'Medium' ? 'bg-yellow-900 text-yellow-300' :
                                                    'bg-red-900 text-red-300'
                                            }`}>
                                            {step.difficulty}
                                        </span>
                                    </div>
                                    <p className="text-sm text-gray-300 mb-1">{step.action}</p>
                                    <p className="text-xs text-gray-500">{step.details}</p>
                                    <div className="flex gap-2 mt-2">
                                        {step.tools?.map((tool: string, tidx: number) => (
                                            <span key={tidx} className="text-xs px-2 py-1 bg-gray-900 rounded text-gray-400">
                                                {tool}
                                            </span>
                                        ))}
                                    </div>
                                </div>
                            ))}
                        </div>
                    </div>
                )}

                {activeTab === 'mitigations' && (
                    <div className="space-y-4">
                        <h3 className="text-lg font-semibold mb-4">Mitigation Recommendations</h3>
                        <p className="text-sm text-gray-400 mb-4">
                            Prioritized security recommendations based on findings
                        </p>

                        <div className="space-y-4">
                            {device.mitigations?.map((mit: any, idx: number) => (
                                <div key={idx} className="bg-gray-900 rounded-lg p-4">
                                    <div className="flex items-start justify-between mb-3">
                                        <div className="flex items-center gap-3">
                                            <span className="text-lg font-bold text-gray-500">#{mit.priority}</span>
                                            <div>
                                                <div className="flex items-center gap-2 mb-1">
                                                    <span className={`px-2 py-1 rounded text-xs font-semibold ${mit.severity === 'Critical' ? 'bg-red-900 text-red-200' :
                                                            mit.severity === 'High' ? 'bg-orange-900 text-orange-200' :
                                                                mit.severity === 'Medium' ? 'bg-yellow-900 text-yellow-200' :
                                                                    'bg-gray-700 text-gray-300'
                                                        }`}>
                                                        {mit.severity}
                                                    </span>
                                                    <span className="text-xs text-gray-500">
                                                        Effort: {mit.effort} | Impact: {mit.impact}
                                                    </span>
                                                </div>
                                                <h4 className="font-semibold">{mit.issue}</h4>
                                            </div>
                                        </div>
                                    </div>

                                    <p className="text-sm text-gray-400 mb-3">{mit.description}</p>

                                    <div className="bg-blue-900/20 border border-blue-500/30 rounded p-3 mb-3">
                                        <p className="text-sm font-semibold text-blue-300 mb-2">
                                            ✓ Recommendation:
                                        </p>
                                        <p className="text-sm text-gray-300">{mit.recommendation}</p>
                                    </div>

                                    <details className="text-sm">
                                        <summary className="cursor-pointer text-gray-400 hover:text-white mb-2">
                                            View Implementation Steps
                                        </summary>
                                        <ol className="list-decimal list-inside space-y-1 ml-2 text-gray-400">
                                            {mit.steps?.map((step: string, sidx: number) => (
                                                <li key={sidx}>{step}</li>
                                            ))}
                                        </ol>
                                    </details>

                                    {mit.compliance?.length > 0 && (
                                        <div className="mt-3 flex gap-2 flex-wrap">
                                            <span className="text-xs text-gray-500">Compliance:</span>
                                            {mit.compliance.map((comp: string, cidx: number) => (
                                                <span key={cidx} className="text-xs px-2 py-1 bg-gray-800 rounded text-gray-400">
                                                    {comp}
                                                </span>
                                            ))}
                                        </div>
                                    )}
                                </div>
                            ))}
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
}

function InfoField({ label, value }: { label: string; value: any }) {
    return (
        <div>
            <p className="text-xs text-gray-500 mb-1">{label}</p>
            <p className="text-sm font-medium">{value || 'N/A'}</p>
        </div>
    );
}
