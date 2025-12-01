type Props = {
  device: any;
};

const fields: Array<{ label: string; key: string }> = [
  { label: "Vendor", key: "vendor" },
  { label: "Model", key: "model" },
  { label: "IP", key: "ip" },
  { label: "Port", key: "port" },
  { label: "Firmware", key: "firmware_version" },
  { label: "Status", key: "status" },
  { label: "Last Seen", key: "last_seen" },
];

export default function DeviceMetaPanel({ device }: Props) {
  return (
    <div className="bg-slate-900/70 border border-slate-800 rounded-xl p-4">
      <h3 className="text-lg font-semibold mb-3">Device Metadata</h3>
      <dl className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-sm">
        {fields.map((field) => (
          <div key={field.key}>
            <dt className="text-slate-500">{field.label}</dt>
            <dd className="font-semibold text-white">
              {device?.[field.key] ?? "—"}
            </dd>
          </div>
        ))}
        <div>
          <dt className="text-slate-500">Location</dt>
          <dd className="font-semibold">
            {device?.geo?.city}, {device?.geo?.country}
          </dd>
        </div>
      </dl>
    </div>
  );
}



