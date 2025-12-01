# Integration of Details Collection into Dashboard UI

## Backend Tasks
- [ ] Create `backend/models/details.py` with DetailsDocument model using Beanie, matching the provided schema.
- [ ] Edit `backend/api/details.py` to add `/all`, `/stats`, `/geodata` endpoints, adapted from the Express code.
- [ ] Edit `backend/modules/summary.py` to use the Details collection for total_devices, vulnerable_devices, critical_findings, severity_breakdown, and other metrics.

## Frontend Tasks
- [ ] Edit `frontend/src/services/api.ts` to add functions for fetching details stats, all details, and geodata.
- [ ] Edit `frontend/src/pages/Dashboard.tsx` to use the new API fetches for populating components like Total Devices, Vulnerable Devices, Critical Findings, Device Discovery Table, GeoLocation Map, Severity Pie Chart, Exposure Feed, etc.

## Followup Steps
- [ ] Ensure MongoDB Atlas is connected and the "details" collection is populated with data.
- [ ] Test the new API endpoints.
- [ ] Run the frontend to verify the dashboard components are populated dynamically.
