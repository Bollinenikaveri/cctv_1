import StatusBadge from "../common/StatusBadge";

type Props = {
  rtsp?: {
    authenticated: boolean;
    snapshot_leak: boolean;
    stream_url: string;
    preview_url?: string;
  };
  onvif?: {
    secure: boolean;
    auth: string;
    profiles: number;
    misconfig?: string;
  };
};

export default function RtspOnvifPanel({ rtsp, onvif }: Props) {
  // Default values if data is undefined
  const rtspData = rtsp || {
    authenticated: false,
    snapshot_leak: false,
    stream_url: "N/A",
  };

  const onvifData = onvif || {
    secure: false,
    auth: "None",
    profiles: 0,
    misconfig: "N/A",
  };

  return (
    <div className="grid lg:grid-cols-2 gap-4">
      <div className="bg-slate-900/70 border border-slate-800 rounded-xl p-4">
        <div className="flex justify-between items-center mb-2">
          <h3 className="font-semibold">RTSP Security</h3>
          <StatusBadge status={rtspData.authenticated ? "secure" : "vulnerable"} />
        </div>
        <ul className="text-sm text-slate-300 space-y-1">
          <li>Authentication: {rtspData.authenticated ? "Required" : "None"}</li>
          <li>Snapshot Leak: {rtspData.snapshot_leak ? "Detected" : "None"}</li>
          <li>Stream URL: {rtspData.stream_url}</li>
        </ul>
        {rtspData.preview_url && (
          <video
            className="mt-3 w-full rounded-lg border border-slate-800"
            src={rtspData.preview_url}
            controls
          />
        )}
      </div>
      <div className="bg-slate-900/70 border border-slate-800 rounded-xl p-4">
        <div className="flex justify-between items-center mb-2">
          <h3 className="font-semibold">ONVIF Configuration</h3>
          <StatusBadge status={onvifData.secure ? "secure" : "vulnerable"} />
        </div>
        <ul className="text-sm text-slate-300 space-y-1">
          <li>Auth Method: {onvifData.auth}</li>
          <li>Profiles: {onvifData.profiles}</li>
          <li>Misconfiguration: {onvifData.misconfig || "None"}</li>
        </ul>
      </div>
    </div>
  );
}




