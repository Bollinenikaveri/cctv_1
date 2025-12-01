# 🎯 VAPT Framework - Complete Usage Guide

## ✅ System Status

**Both components are now running:**
- ✅ **Dashboard:** http://localhost:8501
- ✅ **Backend API:** http://127.0.0.1:8000

---

## 📋 Step-by-Step Usage Guide

### **STEP 1: Open the Dashboard** 🌐

1. Open your web browser (Chrome, Firefox, Edge)
2. Go to: **http://localhost:8501**
3. You should see the **VAPT Framework Dashboard** with 5 tabs

---

### **STEP 2: Start with Simulated Scan** 🎮
*(Recommended for first-time users - No real network scanning)*

1. **Look at the LEFT SIDEBAR** → "Control Panel"
2. Under **"📡 Scanning"** section:
   - **Scan Type:** Select **"Simulated"** (default)
3. Click **"🚀 Run Simulated Scan"** button
4. Wait 2-3 seconds
5. You'll see: **"✓ Scanned 500 devices"**

**What happened?**
- Loaded 500 sample CCTV devices from your dataset
- No real network scanning (safe for testing)
- Data stored in database

---

### **STEP 3: Run ML Predictions** 🤖

Still in the sidebar:

1. Scroll down to **"🤖 ML Operations"** section
2. Click **"⚡ Run ML Predictions"** button
3. Wait ~5 seconds
4. You'll see: **"✓ Predicted 500 devices"**

**What happened?**
- All 4 ML models analyzed each device:
  - Model 1: Breach Probability
  - Model 2: Attack Type
  - Model 3: Impact Score  
  - Model 4: Future Vulnerabilities
- Risk scores calculated
- Results stored in database

---

### **STEP 4: Explore the Dashboard Tabs** 📊

#### **TAB 1: 🌍 Global Map**

**What you'll see:**
- Interactive world map
- 500 devices marked with colored pins:
  - 🔴 **Red** = Critical/High risk
  - 🟡 **Yellow** = Medium risk
  - 🟢 **Green** = Low risk

**What to do:**
1. Zoom in/out using mouse wheel
2. Click on any marker to see device details:
   - IP address
   - Manufacturer (Hikvision, Dahua, etc.)
   - Model number
   - Risk level
   - CVE count

**Key Metrics at Top:**
- Total Devices
- Critical Risk Devices
- High Risk Devices

---

#### **TAB 2: 📋 Device Management**

**What you'll see:**
- Sortable table of all 500 devices
- Columns: IP, Manufacturer, Model, Risk Level, CVEs, etc.

**What to do:**

1. **Filter by Risk Level:**
   - Dropdown at top: Select "CRITICAL" or "HIGH"
   - Table updates to show only those devices

2. **Filter by Manufacturer:**
   - Dropdown: Select "Hikvision" or "Dahua"
   - See only devices from that brand

3. **Search by IP:**
   - Text box: Type "192.168" 
   - Find specific devices

4. **Sort Columns:**
   - Click column headers to sort
   - Click "Risk Score" to see highest risk first

5. **Export Data:**
   - Click **"📥 Export to CSV"** button
   - Download spreadsheet with all devices
   - Open in Excel for analysis

---

#### **TAB 3: 📈 Analytics**

**What you'll see:**
- Beautiful charts and graphs

**Charts Available:**

1. **Risk Distribution (Pie Chart):**
   - Shows % of devices in each risk category
   - Critical, High, Medium, Low

2. **Top Attack Types (Bar Chart):**
   - Most common attack vectors
   - DDoS, Brute Force, Exploitation, etc.

3. **Devices by Manufacturer (Combo Chart):**
   - Bar chart: Number of devices per brand
   - Line: Average risk score per brand

**What to do:**
- Hover over charts for details
- Identify which manufacturers have highest risk
- See most common threats

---

#### **TAB 4: ⚠️ Vulnerabilities**

**What you'll see:**
- Top 10 most critical devices
- Detailed CVE information

**What to do:**

1. **Review Critical Devices:**
   - Listed in order of risk (highest first)
   - Each shows: IP, Manufacturer, Risk Score

2. **Expand Device Cards:**
   - Click **"Show Details"** on any device
   - See full vulnerability list with CVE IDs

3. **View Recommendations:**
   - Each device shows recommended actions:
     - Update firmware
     - Change passwords
     - Disable services
     - Apply patches

4. **Copy CVE IDs:**
   - Use CVE-XXXX-XXXXX to search:
   - https://nvd.nist.gov/vuln/search
   - Get detailed exploit information

---

#### **TAB 5: 🔧 Remediation**

**What you'll see:**
- Kanban board with 3 columns:
  - 📝 **To Do** (new tasks)
  - ⏳ **In Progress** (working on it)
  - ✅ **Completed** (fixed)

**What to do:**

1. **Review Tasks:**
   - Each card = one security task
   - Shows device, issue, priority

2. **Track Progress:**
   - Drag cards between columns (in future version)
   - Mark tasks as you fix them

3. **Priority Levels:**
   - 🔴 **P1** = Critical (fix within 24h)
   - 🟠 **P2** = High (fix within 7 days)
   - 🟡 **P3** = Medium (fix within 30 days)
   - 🟢 **P4** = Low (fix when possible)

---

### **STEP 5: Real Network Scanning** 🔍
*(Advanced - Scans actual network)*

⚠️ **Warning:** Only scan networks you own or have permission to test!

1. **In Sidebar → Scan Type:**
   - Select **"Real Network Scan"**

2. **Enter Your Network IP Range:**
   ```
   Examples:
   192.168.1.0/24   (scans 192.168.1.1 to 192.168.1.254)
   192.168.0.0/24   (scans 192.168.0.1 to 192.168.0.254)
   10.0.0.0/24      (scans 10.0.0.1 to 10.0.0.254)
   ```

3. **Read the Information:**
   - Click **"ℹ️ Scan Information"** expander
   - Understand what will be scanned

4. **Click "🔍 Start Real Network Scan"**

5. **Wait for Results:**
   - Scan takes 30-60 seconds for /24 network
   - Progress shown in sidebar

6. **Review Discovered Devices:**
   - Shows each CCTV/DVR found
   - Manufacturer detected
   - Risk score calculated
   - Vulnerabilities listed

7. **Run ML Predictions Again:**
   - Click **"⚡ Run ML Predictions"**
   - Analyze newly discovered devices

---

## 🎓 Common Use Cases

### **Use Case 1: Security Audit Report**

1. Run simulated scan (or real scan)
2. Run ML predictions
3. Go to **Device Management** tab
4. Click **"📥 Export to CSV"**
5. Open in Excel
6. Create pivot tables and charts
7. Include in security report

### **Use Case 2: Find Highest Risk Devices**

1. Go to **Device Management** tab
2. Filter by Risk Level: **"CRITICAL"**
3. Sort by **"Risk Score"** (descending)
4. Go to **Vulnerabilities** tab
5. Review top 10 critical devices
6. Copy recommendations
7. Create action plan

### **Use Case 3: Manufacturer Analysis**

1. Go to **Analytics** tab
2. Look at **"Devices by Manufacturer"** chart
3. Identify which brands have most devices
4. Note average risk scores
5. Go to **Device Management**
6. Filter by manufacturer
7. Review specific vulnerabilities per brand

### **Use Case 4: Track Remediation**

1. Go to **Vulnerabilities** tab
2. Note recommended actions
3. Go to **Remediation** tab
4. Review tasks in "To Do" column
5. Start fixing issues
6. Track progress through columns
7. Monitor completion

---

## 🔧 Advanced Features

### **API Documentation**

Open in browser: **http://127.0.0.1:8000/docs**

**Available Endpoints:**

- **GET** `/health` - Check system status
- **POST** `/scan-and-pentest/simulated` - Run simulated scan
- **POST** `/scan/ip-range` - Real network scan
- **POST** `/scan/by-manufacturer` - Filter by brand
- **POST** `/ml/predict/all` - Run ML predictions
- **GET** `/overview` - Get all data

### **Using API with Python**

```python
import requests

# Health check
response = requests.get("http://127.0.0.1:8000/health")
print(response.json())

# Scan network
response = requests.post(
    "http://127.0.0.1:8000/scan/ip-range",
    json={"ip_range": "192.168.1.0/24"}
)
print(response.json())

# Run predictions
response = requests.post("http://127.0.0.1:8000/ml/predict/all")
print(response.json())
```

### **Using API with cURL**

```bash
# Health check
curl http://127.0.0.1:8000/health

# Scan network
curl -X POST "http://127.0.0.1:8000/scan/ip-range" \
  -H "Content-Type: application/json" \
  -d "{\"ip_range\": \"192.168.1.0/24\"}"

# Run predictions  
curl -X POST "http://127.0.0.1:8000/ml/predict/all"
```

---

## 📊 Understanding the Results

### **Risk Scores**

| Score | Level | Color | Meaning |
|-------|-------|-------|---------|
| 0-30 | LOW | 🟢 Green | Minor issues, low priority |
| 31-70 | MEDIUM | 🟡 Yellow | Moderate risk, fix soon |
| 71-89 | HIGH | 🟠 Orange | Serious risk, fix quickly |
| 90-100 | CRITICAL | 🔴 Red | Immediate action required |

### **Attack Types**

- **Brute Force:** Attempting to guess passwords
- **DDoS:** Overwhelming device with traffic
- **Exploitation:** Using known vulnerabilities
- **Man-in-the-Middle:** Intercepting communications
- **Denial of Service:** Making device unavailable

### **Common CVEs for CCTV**

- **CVE-2021-36260:** Default credentials
- **CVE-2017-7921:** Bypass authentication
- **CVE-2020-25078:** RTSP stream exposure
- **CVE-2021-33044:** Firmware vulnerabilities
- **CVE-2017-7995:** Command injection

---

## ❓ Troubleshooting

### **Problem: Dashboard won't load**

**Solution:**
1. Check terminal - look for errors
2. Verify URL: http://localhost:8501
3. Try: http://127.0.0.1:8501
4. Restart dashboard:
   ```powershell
   # Press Ctrl+C in terminal, then:
   python -m streamlit run dashboard\app_exclusive.py
   ```

### **Problem: "No data available"**

**Solution:**
1. Run simulated scan first
2. Wait for "✓ Scanned X devices" message
3. Run ML predictions
4. Refresh browser (F5)

### **Problem: ML predictions fail**

**Solution:**
1. Check models are trained:
   ```powershell
   dir ml\models
   ```
   Should see: `*_v2_0.pkl` files

2. If missing, train models:
   ```powershell
   python ml\train_models_comprehensive.py --dataset dataset.csv
   ```

### **Problem: Real scan finds no devices**

**Solutions:**
1. Verify IP range is correct
2. Check firewall isn't blocking
3. Try smaller range first (single IP)
4. Ensure CCTV devices are on network
5. Run as Administrator

### **Problem: Backend API not responding**

**Solution:**
1. Check if running: http://127.0.0.1:8000/health
2. Look at terminal for errors
3. Restart backend:
   ```powershell
   python -m uvicorn backend.main_api:app --host 127.0.0.1 --port 8000 --reload
   ```

---

## 💡 Tips & Best Practices

### **For Best Results:**

1. ✅ Always run ML predictions after scanning
2. ✅ Export data regularly for backup
3. ✅ Start with simulated data to learn system
4. ✅ Use real scanning only on authorized networks
5. ✅ Review vulnerabilities tab for actionable insights
6. ✅ Track remediation progress systematically

### **Performance Tips:**

1. Limit real scans to /24 networks or smaller
2. Export filtered data instead of full dataset
3. Close unused browser tabs
4. Refresh dashboard if it becomes slow

### **Security Tips:**

1. Only scan networks you own
2. Don't store sensitive data in CSV exports
3. Keep ML models updated
4. Review all CVEs on NVD database
5. Implement recommended fixes promptly

---

## 📚 Quick Reference

### **Keyboard Shortcuts**

- **F5** - Refresh dashboard
- **Ctrl + F** - Search in page
- **Ctrl + +/-** - Zoom in/out

### **Common Actions**

| Task | Location | Button |
|------|----------|--------|
| Scan devices | Sidebar | 🚀 Run Simulated Scan |
| Run ML | Sidebar | ⚡ Run ML Predictions |
| Export data | Device Management | 📥 Export to CSV |
| View map | Tab 1 | Global Map |
| See charts | Tab 3 | Analytics |
| Review CVEs | Tab 4 | Vulnerabilities |
| Track fixes | Tab 5 | Remediation |

---

## 🎬 Quick Start Workflow

**Complete workflow in 2 minutes:**

1. ✅ Open http://localhost:8501
2. ✅ Sidebar → Click "🚀 Run Simulated Scan"
3. ✅ Wait for "✓ Scanned 500 devices"
4. ✅ Click "⚡ Run ML Predictions"
5. ✅ Wait for "✓ Predicted 500 devices"
6. ✅ Click **"🌍 Global Map"** tab → See world map
7. ✅ Click **"📋 Device Management"** tab → See table
8. ✅ Click **"📈 Analytics"** tab → See charts
9. ✅ Click **"⚠️ Vulnerabilities"** tab → See critical devices
10. ✅ Click **"🔧 Remediation"** tab → See tasks

**Done! You've now used all major features!**

---

## 📞 Need Help?

**Documentation:**
- `README_COMPREHENSIVE.md` - Complete guide
- `SYSTEM_ARCHITECTURE.md` - Technical details
- `ML_FEATURE_ENGINEERING.md` - ML model info
- `NETWORK_SCANNING_GUIDE.md` - Scanning details
- `PROJECT_SUMMARY.md` - Executive overview

**API Documentation:**
- http://127.0.0.1:8000/docs

**Check System Status:**
- Dashboard: http://localhost:8501
- Backend: http://127.0.0.1:8000/health

---

## 🎉 You're Ready!

Your VAPT Framework is fully operational. Start with the Quick Start Workflow above, then explore advanced features as needed.

**Remember:**
- 🟢 Simulated scans are safe for learning
- 🟡 Real scans require authorization  
- 🔴 Always act on critical vulnerabilities first

**Happy Scanning! 🛡️**

---

**Last Updated:** November 25, 2025  
**Version:** 2.0  
**Status:** Production Ready ✅
