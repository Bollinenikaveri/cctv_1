# Backend API Implementation Guide - Cyber Sankalp

This document provides detailed specifications for implementing the remaining backend API endpoints to complete the Cyber Sankalp SIH-compliant platform.

---

## 🎯 Overview

**Status:** Frontend 95% complete, backend integration pending

**Priority Order:**
1. User-specific scan storage and history
2. Shodan API integration
3. Scheduled scans with APScheduler
4. Report generation (PDF/CSV)

---

## 📡 Required API Endpoints

### 1. Scan Management

#### POST `/api/v1/scan/run`
**Purpose:** Execute scan and store results per user

**Request Body:**
```json
{
  "userId": "string",
  "targets": ["192.168.1.100", "192.168.1.101"],
  "scan_type": "single" | "bulk"
}
```

**Response:**
```json
{
  "scan_id": "uuid",
  "status": "queued",
  "message": "Scan initiated successfully"
}
```

**Implementation Notes:**
- Store scan in MongoDB with userId
- Return scan_id for tracking
- Trigger async scan execution
- Update scan status when complete

**File:** `backend/api/v1/routes/scan.py` (update existing)

---

#### GET `/api/v1/scan/history/:userId`
**Purpose:** Get user's scan history

**Response:**
```json
{
  "count": 5,
  "scans": [
    {
      "scan_id": "uuid",
      "targets": ["192.168.1.100"],
      "status": "completed",
      "started_at": "ISO timestamp",
      "completed_at": "ISO timestamp",
      "summary": {
        "total_devices": 1,
        "vulnerable_devices": 1,
        "critical_findings": 3
      }
    }
  ]
}
```

**File:** `backend/api/v1/routes/scan.py` (new endpoint)

---

#### GET `/api/v1/scan/summary/:userId`
**Purpose:** Get aggregated dashboard metrics for user

**Response:**
```json
{
  "total_devices": 10,
  "vulnerable_devices": 7,
  "critical_findings": 15,
  "breach_probability_avg": 67
}
```

**File:** `backend/api/v1/routes/scan.py` (new endpoint)

---

### 2. Shodan Integration

#### GET `/api/v1/shodan/search?model=<model>&location=<location>`
**Purpose:** Search Shodan for CCTV devices

**Query Parameters:**
- `model`: CCTV model (e.g., "Hikvision", "Dahua")
- `location`: City or country (e.g., "Mumbai", "India")

**Response:**
```json
{
  "count": 150,
  "devices": [
    {
      "ip": "203.0.113.1",
      "port": 8080,
      "model": "Hikvision DS-2CD2032",
      "location": "Mumbai, India",
      "isp": "Reliance Jio",
      "asn": "AS55836",
      "protocols": ["HTTP", "RTSP"],
      "cves": ["CVE-2021-36260", "CVE-2020-25078"]
    }
  ]
}
```

**Implementation:**
- Use Shodan Python API: `pip install shodan`
- API Key from environment variable
- Cache results for 1 hour
- Handle rate limiting

**File:** `backend/api/v1/routes/shodan_search.py` (new)

**Example Code:**
```python
import shodan
from fastapi import APIRouter, Query

router = APIRouter()
api = shodan.Shodan(SHODAN_API_KEY)

@router.get("/search")
async def search_shodan(
    model: str = Query(...),
    location: str = Query(...)
):
    query = f"product:{model} country:{location}"
    results = api.search(query)
    return {"count": results['total'], "devices": results['matches']}
```

---

### 3. Scheduled Scans

#### POST `/api/v1/scan/schedule`
**Purpose:** Create scheduled scan

**Request Body:**
```json
{
  "userId": "string",
  "name": "Daily CCTV Scan",
  "targets": ["192.168.1.0/24"],
  "schedule": "0 2 * * *",
  "enabled": true
}
```

**Response:**
```json
{
  "schedule_id": "uuid",
  "next_run": "ISO timestamp"
}
```

**File:** `backend/api/v1/routes/scheduled_scans.py` (new)

---

#### GET `/api/v1/scan/schedule/:userId`
**Purpose:** Get user's scheduled scans

**Response:**
```json
{
  "schedules": [
    {
      "schedule_id": "uuid",
      "name": "Daily CCTV Scan",
      "targets": ["192.168.1.0/24"],
      "schedule": "0 2 * * *",
      "enabled": true,
      "last_run": "ISO timestamp",
      "next_run": "ISO timestamp"
    }
  ]
}
```

---

#### PUT `/api/v1/scan/schedule/:scheduleId`
**Purpose:** Update scheduled scan

**Request Body:** Same as POST

---

#### DELETE `/api/v1/scan/schedule/:scheduleId`
**Purpose:** Delete scheduled scan

---

### 4. Reports

#### GET `/api/v1/report/download?userId=<userId>&scanId=<scanId>&type=<pdf|csv|json>`
**Purpose:** Generate and download report

**Query Parameters:**
- `userId`: User ID
- `scanId`: Scan ID (optional, defaults to latest)
- `type`: pdf | csv | json

**Response:** File download

**Implementation:**
- PDF: Use `reportlab` or `weasyprint`
- CSV: Use `pandas`
- Include: scan summary, vulnerability details, recommendations

**File:** `backend/api/v1/routes/reports.py` (new)

---

### 5. ML Analytics

#### GET `/api/v1/ml/analysis/latest/:userId`
**Purpose:** Get ML predictions for latest scan

**Response:**
```json
{
  "breach_probability": 67,
  "risk_score": 8.5,
  "predicted_attack": "Brute Force",
  "confidence": 0.87,
  "recommendations": [
    "Update firmware immediately",
    "Change default credentials"
  ]
}
```

**File:** Verify existing endpoint

---

## 🗄️ MongoDB Schema Updates

### Scans Collection
```javascript
{
  _id: ObjectId,
  userId: ObjectId,          // NEW: User-specific
  scan_id: String,
  targets: [String],
  scan_type: String,
  status: String,
  started_at: Date,
  completed_at: Date,
  results: {
    summary: {
      total_devices: Number,
      vulnerable_devices: Number,
      critical_findings: Number,
      breach_probability_avg: Number
    },
    devices: [Object],
    vulnerabilities: [Object]
  }
}
```

### ScheduledScans Collection (NEW)
```javascript
{
  _id: ObjectId,
  userId: ObjectId,
  schedule_id: String,
  name: String,
  targets: [String],
  schedule: String,          // CRON format
  enabled: Boolean,
  last_run: Date,
  next_run: Date,
  total_runs: Number,
  successful_runs: Number,
  failed_runs: Number,
  created_at: Date
}
```

---

## ⏰ APScheduler Setup

**Installation:**
```bash
pip install apscheduler
```

**Implementation in `backend/services/scheduler_service.py`:**
```python
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

scheduler = BackgroundScheduler()

def add_scheduled_scan(schedule_id, cron, targets, user_id):
    scheduler.add_job(
        func=execute_scan,
        trigger=CronTrigger.from_crontab(cron),
        args=[targets, user_id, schedule_id],
        id=schedule_id,
        replace_existing=True
    )

def execute_scan(targets, user_id, schedule_id):
    # Trigger scan
    # Save results
    # Update schedule last_run
    pass

scheduler.start()
```

**Initialize in `backend/app.py`:**
```python
from services.scheduler_service import scheduler

@app.on_event("startup")
async def startup_event():
    # Load existing schedules from DB
    # Add to scheduler
    pass
```

---

## 🔗 Frontend Integration Points

**After backend implementation, update:**

1. `frontend/src/services/api.ts`:
   - Add new API functions for all endpoints
   - Update existing functions to include userId

2. `frontend/src/pages/Dashboard.tsx`:
   - Replace `fetchSummary()` with `fetchUserSummary(userId)`
   - Replace `fetchAllDetails()` with `fetchUserScanHistory(userId)`

3. `frontend/src/components/modals/RunScanModal.tsx`:
   - Call `runScan({ userId, targets })` on submit
   - Invalidate queries after scan

4. `frontend/src/pages/GlobalDashboard.tsx`:
   - Call `searchShodan(model, location)` from search bar
   - Display results in table

5. `frontend/src/pages/ScheduledScans.tsx`:
   - Connect to schedule CRUD endpoints

6. `frontend/src/components/layout/Topbar.tsx`:
   - Wire Reports dropdown to download functions

---

## ✅ Testing Checklist

**Backend:**
- [ ] Scan storage includes userId
- [ ] Scan history returns user-specific data
- [ ] Shodan search returns results
- [ ] Scheduled scans created successfully
- [ ] APScheduler triggers scans
- [ ] Reports generate correctly

**Integration:**
- [ ] Login → Empty dashboard (new user)
- [ ] Run scan → Dashboard updates
- [ ] Scan history appears in dashboard
- [ ] Shodan search displays results
- [ ] Schedule created → Appears in list
- [ ] Report downloads work

---

## 📝 Implementation Priority

**Week 1: Core Scanning**
1. Update scan endpoints for user-specific storage
2. Implement scan history endpoint
3. Update frontend to use new endpoints

**Week 2: Shodan & Schedules**
4. Implement Shodan search endpoint
5. Add scheduled scans CRUD
6. Set up APScheduler

**Week 3: Reports & Testing**
7. Implement report generation
8. End-to-end testing
9. Bug fixes and optimization

---

**Status:** Frontend ready for backend integration. All specifications provided above.
