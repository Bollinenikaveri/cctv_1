# Testing & Deployment Guide

## Backend

### Unit / Smoke Tests

1. **Environment**
   ```bash
   cd backend
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. **Run FastAPI locally**
   ```bash
   uvicorn app:app --reload
   ```
3. **Optional scripts**
   - Seed sample devices: `backend\.venv\Scripts\python.exe backend\scripts\seed_sample_data.py`
   - Ingest CVE feed: `backend\.venv\Scripts\python.exe backend\scripts\fetch_cve_feed.py`
   - ML demo: `backend\.venv\Scripts\python.exe backend\scripts\run_ml_demo.py`

### Recommended Checks

- `read_lints` (already clean) or run `ruff`/`flake8` if added later.
- Add PyTest suite for modules (`tests/` placeholder) before production.

## Frontend

1. Install deps (`npm install`).
2. Start dev server (`npm run dev`).
3. Production build & static analysis:
   ```bash
   npm run build
   ```

## Integration Tests (Manual Workflow)

1. Start backend + frontend.
2. Seed devices (optional) to ensure dashboards have data.
3. Use Postman/Thunder client for core APIs:
   - `/discover/ip-range` with sample range
   - `/scans/{device}/run` for automated VAPT
   - `/ml/predict-risk` with feature vector
   - `/cve/recent` and `/cve/ingest`
4. Validate PDF/CSV exports by hitting `/reports/export/pdf` and `/exports/csv/vulnerabilities`.

## Deployment

- **Backend**
  - Containerize with Python base image, install requirements, run `uvicorn app:app --host 0.0.0.0 --port 8000`.
  - Configure environment via `.env`:
    ```env
    MONGO_URI=mongodb://mongo:27017
    DB_NAME=cctv_vapt
    API_PREFIX=/api/v1
    ```
  - Add reverse proxy (nginx) for TLS/headers.
- **Frontend**
  - `npm run build` generates assets under `frontend/dist`. Serve via nginx/CloudFront etc.
  - Set `VITE_API_URL` to backend endpoint.

## Monitoring & Next Steps

- Add logging/metrics (e.g., Prometheus/Grafana).
- Implement RBAC + JWT for API endpoints.
- Integrate CI (GitHub Actions) for lint/test/build pipelines.



