# API Specification

## Base URL

```
http://localhost:8000/api/v1
```

## Endpoints

### Devices
- `GET /devices` – list discovered devices
- `POST /devices` – add manual device
- `POST /devices/discover` – run automated discovery
- `GET /devices/{id}` – fetch single device

### Scans
- `GET /scans/{device_id}/vulnerabilities` – get last scan results
- `POST /scans/{device_id}/run` – trigger new scan

### Analytics
- `GET /analytics/ml-insights` – machine learning metrics
- `POST /ml/predict-risk` – calculate risk score from feature vector
- `POST /ml/predict-attack-type` – predict likely attack chain
- `POST /ml/recommend-fixes` – mitigation recommendations

### CVE Intelligence
- `GET /cve/recent` – latest CVE records correlated to CCTV/DVR devices
- `POST /cve/ingest` – pull newest CVE feed (protected admin action)
- `GET /cve/device/{id}` – CVE mapping for specific device

### AI Assistant
- `POST /ai/assist` – invoke Hugging Face model for mitigation insights (requires `HF_API_KEY`)

### Reports
- `GET /reports/summary` – dashboard summary payload
- `GET /reports/export/pdf` – downloadable PDF report

### Exports
- `GET /exports/csv/vulnerabilities` – CSV export of findings

## Sample Responses

### Devices
```json
{
  "items": [
    {
      "_id": "66b2e9f2b8",
      "ip": "192.168.1.45",
      "port": 554,
      "vendor": "Hikvision",
      "model": "DS-2CD2143G0",
      "firmware_version": "V5.5.82",
      "status": "vulnerable",
      "last_seen": "2025-11-20T09:21:14Z",
      "geo": {
        "country": "IN",
        "city": "New Delhi",
        "isp": "Airtel",
        "external": true
      }
    }
  ]
}
```

### ML Insights
```json
{
  "breach_probability": 82,
  "attack_type": "Credential Stuffing",
  "impact_score": 7.8,
  "future_vulnerability_prediction": "High",
  "feature_importance": [
    {"name": "Open Ports", "value": 0.32},
    {"name": "Firmware Age", "value": 0.28}
  ]
}
```

## Authentication

Add bearer token validation via API gateway when integrating with production SIH stack.

## Status Codes
- 200 Success responses
- 201 Created
- 400 Validation errors
- 404 Missing resource
- 500 Internal issues (log & escalate)

