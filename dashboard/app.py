# dashboard/app.py
import json
import os
from typing import Optional
from datetime import datetime

import pandas as pd
import requests
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import folium
from streamlit_folium import st_folium

# Port to service name mapping
PORT_SERVICES = {
    80: 'HTTP',
    443: 'HTTPS',
    554: 'RTSP (Streaming)',
    8000: 'HTTP-Alt/DVR',
    8080: 'HTTP-Proxy',
    8554: 'RTSP-Alt',
    37777: 'DVR Proprietary',
    23: 'Telnet (Insecure!)',
    22: 'SSH',
    21: 'FTP',
    3389: 'RDP',
    5000: 'UPnP',
    9000: 'Web Interface',
    10000: 'Web Interface'
}

def format_ports_with_services(ports):
    """Format port list with service names."""
    if not ports:
        return 'N/A'
    formatted = []
    for p in ports:
        port_num = int(p) if isinstance(p, (int, str)) else p.get('port', 0)
        service = PORT_SERVICES.get(port_num, 'Unknown')
        formatted.append(f"{port_num} ({service})")
    return ', '.join(formatted)

# ------------------------
# Config - read from config/settings.json if available
# ------------------------
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_BACKEND = "http://127.0.0.1:8000"
SETTINGS_PATH = os.path.join(ROOT, "config", "settings.json")

BACKEND_URL = DEFAULT_BACKEND
if os.path.exists(SETTINGS_PATH):
    try:
        with open(SETTINGS_PATH, "r") as f:
            cfg = json.load(f)
            # allow override if user changed port or host
            if cfg.get("BACKEND_URL"):
                BACKEND_URL = cfg.get("BACKEND_URL")
            elif cfg.get("HOST") and cfg.get("PORT"):
                BACKEND_URL = f"http://{cfg.get('HOST')}:{cfg.get('PORT')}"
            else:
                # keep default or MODEL_VERSION etc.
                BACKEND_URL = cfg.get("BACKEND_URL", BACKEND_URL)
    except Exception:
        # ignore config parse errors and use default
        BACKEND_URL = DEFAULT_BACKEND

# helpful path to uploaded client docx (developer instruction)
CLIENT_DOC_PATH = "/mnt/data/client.docx"

# ------------------------
# Helpers
# ------------------------
REQUEST_TIMEOUT = 5  # seconds
ML_TIMEOUT = 60  # seconds for ML predictions (they take longer)


def backend_get(path: str) -> Optional[dict]:
    url = f"{BACKEND_URL.rstrip('/')}{path}"
    try:
        resp = requests.get(url, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.RequestException as e:
        # return structured error so UI can handle it
        return {"_error": True, "message": str(e), "url": url}


def backend_post(path: str, timeout: int = None) -> Optional[dict]:
    url = f"{BACKEND_URL.rstrip('/')}{path}"
    try:
        resp = requests.post(url, timeout=timeout or REQUEST_TIMEOUT)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.RequestException as e:
        return {"_error": True, "message": str(e), "url": url}


# ------------------------
# Helper function to clear database (used by Clear All button)
# ------------------------
def clear_database_on_startup():
    """Clear database to ensure empty state"""
    import sqlite3
    db_path = os.path.join(ROOT, "database", "cctv.db")
    
    if not os.path.exists(db_path):
        return
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Clear all tables
        cursor.execute("DELETE FROM predictions")
        cursor.execute("DELETE FROM pentest_results")
        cursor.execute("DELETE FROM scans")
        cursor.execute("DELETE FROM devices")
        
        # Reset auto-increment
        cursor.execute("DELETE FROM sqlite_sequence")
        
        conn.commit()
        conn.close()
    except Exception:
        pass  # Silently fail if database doesn't exist yet

# Initialize session state
if 'session_initialized' not in st.session_state:
    st.session_state.session_initialized = True
    st.session_state.data_loaded = False

# ------------------------
# Streamlit UI
# ------------------------
st.set_page_config(
    page_title="CCTV Security VAPT", 
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'About': "CCTV Security Vulnerability Assessment & Penetration Testing Framework"
    }
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        padding: 1rem 0;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: #f0f2f6;
        border-radius: 8px 8px 0 0;
        padding: 10px 20px;
    }
    .stTabs [aria-selected="true"] {
        background-color: #667eea;
        color: white;
    }
    .vulnerability-card {
        border-left: 4px solid #f43f5e;
        padding-left: 1rem;
        margin: 0.5rem 0;
    }
    .success-card {
        border-left: 4px solid #10b981;
        padding-left: 1rem;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<h1 class="main-header">🛡️ CCTV Security VAPT Framework</h1>', unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: #6b7280; font-size: 1.1rem;'>Automated Vulnerability Assessment & Penetration Testing for CCTV Devices</p>", unsafe_allow_html=True)
st.markdown("---")

# Sidebar - actions
st.sidebar.markdown("### 🎯 Control Panel")
st.sidebar.markdown("---")

# IP Address Input Section
st.sidebar.markdown("#### 🔍 Network Scanning")
scan_mode = st.sidebar.radio(
    "Select Scan Mode:", 
    ["🎯 Single IP", "🌐 IP Range"],
    help="Choose scanning method - Simulated mode removed, use file upload for testing"
)

if "Single IP" in scan_mode:
    ip_address = st.sidebar.text_input(
        "🎯 IP Address:", 
        placeholder="e.g., 192.168.1.100",
        help="Enter target device IP address"
    )
    use_cve_api = st.sidebar.checkbox(
        "🔐 Fetch Real CVE Data", 
        value=False,
        help="Query NVD database for real vulnerabilities (slower but more accurate). Uncheck for faster scanning."
    )
    
    if st.sidebar.button("🚀 Start Scan", type="primary", use_container_width=True):
        if ip_address:
            with st.spinner(f"Scanning {ip_address}... This may take up to 2 minutes"):
                try:
                    resp = requests.post(
                        f"{BACKEND_URL}/scan/single-ip",
                        json={"ip_address": ip_address, "use_cve_api": use_cve_api},
                        timeout=120
                    )
                    if resp.status_code == 200:
                        result = resp.json()
                        if result.get("is_cctv"):
                            st.sidebar.success(f"✅ CCTV Device Found!")
                            st.sidebar.write(f"Manufacturer: {result['device']['manufacturer']}")
                            st.sidebar.write(f"Model: {result['device']['model']}")
                            st.sidebar.write(f"Vulnerabilities: {result['vulnerability_count']}")
                            st.sidebar.write(f"Risk Score: {result['risk_score']}")
                        else:
                            st.sidebar.info(result.get("message"))
                    else:
                        st.sidebar.error("Scan failed")
                except Exception as e:
                    st.sidebar.error(f"Error: {str(e)}")
        else:
            st.sidebar.warning("Please enter an IP address")

elif "IP Range" in scan_mode:
    ip_range = st.sidebar.text_input(
        "🌐 IP Range (CIDR):", 
        placeholder="e.g., 192.168.1.0/24",
        help="Enter network range in CIDR notation"
    )
    use_cve_api = st.sidebar.checkbox(
        "🔐 Fetch Real CVE Data", 
        value=False,
        help="Query NVD database (slower but more accurate). Uncheck for faster scanning."
    )
    
    if st.sidebar.button("🚀 Scan Network", type="primary", use_container_width=True):
        if ip_range:
            with st.spinner(f"Scanning {ip_range}... This may take 5-10 minutes for large ranges"):
                try:
                    resp = requests.post(
                        f"{BACKEND_URL}/scan/ip-range",
                        json={"ip_range": ip_range, "use_cve_api": use_cve_api},
                        timeout=600
                    )
                    if resp.status_code == 200:
                        result = resp.json()
                        st.sidebar.success(f"✅ Scan Complete!")
                        st.sidebar.write(f"Total devices: {result.get('total_devices_found', 0)}")
                        st.sidebar.write(f"CCTV devices: {result.get('cctv_devices_found', 0)}")
                    else:
                        st.sidebar.error("Scan failed")
                except Exception as e:
                    st.sidebar.error(f"Error: {str(e)}")
        else:
            st.sidebar.warning("Please enter an IP range")

# Dataset Upload Section
st.sidebar.markdown("---")
st.sidebar.markdown("#### 📤 Upload Dataset")
uploaded_file = st.sidebar.file_uploader(
    "Choose File", 
    type=['json', 'csv'],
    help="Upload vulnerability dataset (JSON or CSV format)"
)

if uploaded_file is not None:
    if st.sidebar.button("📥 Process Dataset", type="primary", use_container_width=True):
        with st.spinner("Uploading and processing dataset..."):
            try:
                files = {"file": (uploaded_file.name, uploaded_file.getvalue())}
                resp = requests.post(f"{BACKEND_URL}/upload/vulnerability-dataset", files=files, timeout=30)
                if resp.status_code == 200:
                    result = resp.json()
                    st.session_state.data_loaded = True  # Mark that data is now loaded
                    st.sidebar.success(f"✅ Dataset uploaded!")
                    st.sidebar.write(f"Records: {result.get('total_records', 0)}")
                    st.sidebar.write(f"Devices: {result.get('devices_inserted', 0)}")
                    st.sidebar.write(f"Vulnerabilities: {result.get('pentest_results_inserted', 0)}")
                    st.sidebar.info("🔄 Refreshing dashboard...")
                    st.rerun()  # Auto-refresh to show new data
                else:
                    st.sidebar.error("Upload failed")
            except Exception as e:
                st.sidebar.error(f"Error: {str(e)}")

# ML Predictions
st.sidebar.markdown("---")
st.sidebar.markdown("#### 🤖 AI Analysis")

if st.sidebar.button("🧠 Run ML Predictions", use_container_width=True):
    with st.spinner("Running ML predictions..."):
        resp = backend_post("/ml/predict/all", timeout=ML_TIMEOUT)
        if resp and resp.get("_error"):
            st.sidebar.error("Failed to run ML predictions: " + resp.get("message", ""))
        else:
            st.sidebar.success(f"ML predictions generated: {resp.get('count',0)} devices.")

# Global CCTV Scan Section
st.sidebar.markdown("---")
st.sidebar.markdown("#### 🌍 Global CCTV Scan")

with st.sidebar.expander("🔍 Search Worldwide", expanded=False):
    global_location = st.text_input(
        "📍 Location",
        placeholder="e.g., India, US, Singapore",
        help="Enter country, city, or country code",
        key="sidebar_location"
    )
    
    global_vendor = st.selectbox(
        "🏭 Vendor",
        ["All", "Hikvision", "Dahua", "Axis", "Uniview", "Foscam"],
        key="sidebar_vendor"
    )
    
    global_model = st.text_input(
        "📹 Model",
        placeholder="e.g., DS-2CD",
        help="Enter CCTV model name (optional)",
        key="sidebar_model"
    )
    
    global_severity = st.selectbox(
        "⚠️ Severity",
        ["All", "Critical", "High", "Medium", "Low"],
        key="sidebar_severity"
    )
    
    global_max_results = st.slider(
        "📊 Max Results",
        min_value=10,
        max_value=200,
        value=50,
        step=10,
        key="sidebar_max_results"
    )
    
    if st.button("🔍 Search Global Map", type="primary", use_container_width=True):
        if not global_location and global_vendor == "All":
            st.warning("⚠️ Enter location or select vendor")
        else:
            # Store search params in session state to trigger search in main area
            st.session_state.global_search_params = {
                "location": global_location if global_location else None,
                "vendor": global_vendor if global_vendor != "All" else None,
                "model": global_model if global_model else None,
                "severity": global_severity.lower() if global_severity != "All" else None,
                "max_results": global_max_results
            }
            st.session_state.trigger_global_search = True
            st.rerun()

col1, col2 = st.sidebar.columns(2)
with col1:
    if st.button("🔄 Refresh", use_container_width=True):
        st.rerun()
with col2:
    if st.button("🗑️ Clear All", use_container_width=True):
        clear_database_on_startup()
        st.session_state.data_loaded = False
        st.session_state.session_initialized = False
        st.rerun()

st.sidebar.markdown("---")
st.sidebar.markdown("#### 📄 Export")
if st.sidebar.button("📥 Download PDF Report", type="primary", use_container_width=True):
    with st.spinner("Generating PDF report..."):
        try:
            resp = requests.get(f"{BACKEND_URL}/export/pdf-report", timeout=60)
            if resp.status_code == 200:
                st.sidebar.download_button(
                    label="💾 Save PDF",
                    data=resp.content,
                    file_name=f"CCTV_VAPT_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
                st.sidebar.success("✅ PDF Generated!")
            else:
                st.sidebar.error("Failed to generate PDF")
        except Exception as e:
            st.sidebar.error(f"Error: {str(e)}")

st.sidebar.markdown("---")
st.sidebar.markdown("#### 🟢 System Status")
health_resp = backend_get("/health")
if health_resp and isinstance(health_resp, dict) and not health_resp.get("_error"):
    st.sidebar.success("✅ Backend Online")
    st.sidebar.caption(f"🔧 Mode: {health_resp.get('mode', 'unknown')}")
else:
    st.sidebar.error("❌ Backend Offline")
    if health_resp and health_resp.get("_error"):
        st.sidebar.caption(health_resp.get("message"))
    if st.sidebar.button("🔁 Retry Connection"):
        st.rerun()

# ------------------------
# Main content: Overview
# ------------------------
overview = backend_get("/overview")

if not overview or overview.get("_error"):
    # Show welcome screen when no data
    st.markdown("""
        <div style='text-align: center; padding: 3rem;'>
            <h2>👋 Welcome to CCTV Security VAPT Framework</h2>
            <p style='color: #6b7280; font-size: 1.2rem; margin: 2rem 0;'>
                Get started by scanning your network or uploading a vulnerability dataset
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
            <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 2rem; border-radius: 15px; color: white; text-align: center; height: 250px;'>
                <div style='font-size: 3rem; margin-bottom: 1rem;'>🎯</div>
                <h3>Scan Network</h3>
                <p>Enter IP address or range to discover CCTV devices and vulnerabilities</p>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
            <div style='background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); padding: 2rem; border-radius: 15px; color: white; text-align: center; height: 250px;'>
                <div style='font-size: 3rem; margin-bottom: 1rem;'>📤</div>
                <h3>Upload Dataset</h3>
                <p>Import existing vulnerability data (JSON or CSV format)</p>
            </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
            <div style='background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); padding: 2rem; border-radius: 15px; color: white; text-align: center; height: 250px;'>
                <div style='font-size: 3rem; margin-bottom: 1rem;'>🔍</div>
                <h3>Network Scan</h3>
                <p>Scan IP addresses to discover live CCTV devices</p>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br><br>", unsafe_allow_html=True)
    
    # Feature highlights
    st.markdown("### ✨ Key Features")
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""
        - 🔍 **Network Scanning** - Discover CCTV devices on your network
        - 🔐 **Vulnerability Detection** - Real-time CVE database integration
        - 📊 **Risk Assessment** - Automated security scoring
        - 🤖 **AI Analysis** - Machine learning predictions
        """)
    
    with col2:
        st.markdown("""
        - 📈 **Interactive Dashboards** - Visual analytics and charts
        - 🌍 **Geographic Mapping** - Device location tracking
        - 📝 **Detailed Reports** - Comprehensive vulnerability analysis
        - 💾 **Data Export** - Export results in multiple formats
        """)
    
    if overview and overview.get("_error"):
        st.error(f"⚠️ Backend Error: {overview.get('message')}")
    
    st.stop()

devices = overview.get("devices", []) or []
pentest_results = overview.get("pentest_results", []) or []
predictions = overview.get("predictions", []) or []

# Only show dashboard if data exists
if not devices and not pentest_results:
    st.info("ℹ️ No data available yet. Use the control panel to get started.")
    st.stop()

# Top metrics with enhanced styling
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown("""
        <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 1.5rem; border-radius: 10px; text-align: center;'>
            <h1 style='color: white; margin: 0;'>{}</h1>
            <p style='color: rgba(255,255,255,0.9); margin: 0;'>📹 Total Devices</p>
        </div>
    """.format(len(devices)), unsafe_allow_html=True)

with col2:
    st.markdown("""
        <div style='background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); padding: 1.5rem; border-radius: 10px; text-align: center;'>
            <h1 style='color: white; margin: 0;'>{}</h1>
            <p style='color: rgba(255,255,255,0.9); margin: 0;'>🔍 Scan Results</p>
        </div>
    """.format(len(pentest_results)), unsafe_allow_html=True)

with col3:
    critical_count = sum(1 for p in pentest_results if p.get('risk_score', 0) >= 80)
    st.markdown("""
        <div style='background: linear-gradient(135deg, #fa709a 0%, #fee140 100%); padding: 1.5rem; border-radius: 10px; text-align: center;'>
            <h1 style='color: white; margin: 0;'>{}</h1>
            <p style='color: rgba(255,255,255,0.9); margin: 0;'>⚠️ Critical Risks</p>
        </div>
    """.format(critical_count), unsafe_allow_html=True)

with col4:
    st.markdown("""
        <div style='background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); padding: 1.5rem; border-radius: 10px; text-align: center;'>
            <h1 style='color: white; margin: 0;'>{}</h1>
            <p style='color: rgba(255,255,255,0.9); margin: 0;'>🤖 ML Predictions</p>
        </div>
    """.format(len(predictions)), unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# Devices table with enhanced design
st.markdown("### 📊 CCTV Device Inventory")
if devices:
    df_devices = pd.DataFrame(devices)
    # safe column fill
    if "ip" not in df_devices.columns:
        df_devices["ip"] = ""
    
    # Show device count by manufacturer with better visualization
    if "manufacturer" in df_devices.columns:
        st.markdown("#### 🏗️ Manufacturer Distribution")
        manufacturer_counts = df_devices["manufacturer"].value_counts()
        
        # Create interactive plotly chart
        fig = px.bar(
            x=manufacturer_counts.index, 
            y=manufacturer_counts.values,
            labels={'x': 'Manufacturer', 'y': 'Device Count'},
            color=manufacturer_counts.values,
            color_continuous_scale='Viridis'
        )
        fig.update_layout(
            showlegend=False,
            height=400,
            xaxis_title="Manufacturer",
            yaxis_title="Number of Devices"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("#### 📋 Device Details")
    st.dataframe(
        df_devices.fillna("").astype(str), 
        use_container_width=True,
        height=400
    )
else:
    st.info("ℹ️ No devices found. Use the control panel to scan for CCTV devices or upload a dataset.")

# Enhanced Vulnerability Display
st.markdown("---")
st.markdown("### 🔐 Vulnerability Analysis & Risk Assessment")
if devices and pentest_results:
    # Create tabs for different views
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Dashboard", "🎯 Device Details", "⚠️ Critical CVEs", "🌍 Global CCTV Map"])
    
    with tab1:
        # Vulnerability statistics with enhanced design
        st.markdown("#### 📈 Security Metrics")
        col1, col2, col3, col4 = st.columns(4)
        
        total_vulns = sum(len(p.get('issues', [])) for p in pentest_results)
        critical_devices = sum(1 for p in pentest_results if p.get('risk_score', 0) >= 80)
        high_devices = sum(1 for p in pentest_results if 60 <= p.get('risk_score', 0) < 80)
        medium_devices = sum(1 for p in pentest_results if 40 <= p.get('risk_score', 0) < 60)
        
        with col1:
            st.markdown("""
                <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 1rem; border-radius: 8px; text-align: center;'>
                    <h2 style='color: white; margin: 0;'>{}</h2>
                    <p style='color: rgba(255,255,255,0.9); margin: 0; font-size: 0.9rem;'>Total Vulnerabilities</p>
                </div>
            """.format(total_vulns), unsafe_allow_html=True)
        
        with col2:
            st.markdown("""
                <div style='background: linear-gradient(135deg, #f43f5e 0%, #dc2626 100%); padding: 1rem; border-radius: 8px; text-align: center;'>
                    <h2 style='color: white; margin: 0;'>{}</h2>
                    <p style='color: rgba(255,255,255,0.9); margin: 0; font-size: 0.9rem;'>🔴 Critical</p>
                </div>
            """.format(critical_devices), unsafe_allow_html=True)
        
        with col3:
            st.markdown("""
                <div style='background: linear-gradient(135deg, #f97316 0%, #ea580c 100%); padding: 1rem; border-radius: 8px; text-align: center;'>
                    <h2 style='color: white; margin: 0;'>{}</h2>
                    <p style='color: rgba(255,255,255,0.9); margin: 0; font-size: 0.9rem;'>🟠 High</p>
                </div>
            """.format(high_devices), unsafe_allow_html=True)
        
        with col4:
            st.markdown("""
                <div style='background: linear-gradient(135deg, #fbbf24 0%, #f59e0b 100%); padding: 1rem; border-radius: 8px; text-align: center;'>
                    <h2 style='color: white; margin: 0;'>{}</h2>
                    <p style='color: rgba(255,255,255,0.9); margin: 0; font-size: 0.9rem;'>🟡 Medium</p>
                </div>
            """.format(medium_devices), unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Risk distribution with interactive chart
        df_pentest = pd.DataFrame(pentest_results)
        if "risk_score" in df_pentest.columns:
            df_pentest["risk_group"] = df_pentest["risk_score"].apply(
                lambda s: "Critical (80+)" if s >= 80 else (
                    "High (60-79)" if s >= 60 else (
                        "Medium (40-59)" if s >= 40 else "Low (<40)"
                    )
                )
            )
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("#### 🎯 Risk Level Distribution")
                risk_counts = df_pentest["risk_group"].value_counts()
                
                # Create pie chart
                fig = px.pie(
                    values=risk_counts.values,
                    names=risk_counts.index,
                    color_discrete_sequence=['#dc2626', '#ea580c', '#f59e0b', '#10b981']
                )
                fig.update_traces(textposition='inside', textinfo='percent+label')
                fig.update_layout(height=350)
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                st.markdown("#### 📉 Risk Score Distribution")
                fig = px.histogram(
                    df_pentest,
                    x="risk_score",
                    nbins=20,
                    color_discrete_sequence=['#667eea']
                )
                fig.update_layout(
                    xaxis_title="Risk Score",
                    yaxis_title="Number of Devices",
                    showlegend=False,
                    height=350
                )
                st.plotly_chart(fig, use_container_width=True)
    
    with tab2:
        # Vulnerability breakdown by device
        st.markdown("#### Vulnerabilities by Device")
        
        for idx, result in enumerate(pentest_results):
            # Handle both database and synthetic data formats
            device_ip = result.get('device_ip', result.get('ip_address', result.get('ip', 'Unknown')))
            risk_score = result.get('risk_score', 0)
            
            # Handle different vulnerability formats
            vulnerabilities = []
            
            # Check for issues field (database format)
            issues = result.get('issues', [])
            if issues:
                for issue in issues:
                    if isinstance(issue, str):
                        # Try to parse as JSON if it looks like a vulnerability object
                        if issue.startswith('{'):
                            try:
                                vuln_obj = json.loads(issue)
                                vulnerabilities.append(vuln_obj)
                            except:
                                # It's a CVE ID or string
                                vulnerabilities.append({
                                    'cve_id': issue,
                                    'name': issue,
                                    'description': issue,
                                    'cvss_score': 0,
                                    'severity': 'UNKNOWN'
                                })
                        else:
                            # Plain string (CVE ID or vulnerability name)
                            vulnerabilities.append({
                                'cve_id': issue if 'CVE' in issue else '',
                                'name': issue,
                                'description': issue,
                                'cvss_score': 0,
                                'severity': 'UNKNOWN'
                            })
                    elif isinstance(issue, dict):
                        vulnerabilities.append(issue)
            
            # Check for vulnerabilities field (synthetic data format)
            if result.get('vulnerabilities'):
                vuln_list = result.get('vulnerabilities', [])
                if isinstance(vuln_list, list):
                    vulnerabilities.extend(vuln_list)
            
            # Determine risk level color
            if risk_score >= 80:
                risk_color = "🔴"
                risk_level = "CRITICAL"
            elif risk_score >= 60:
                risk_color = "🟠"
                risk_level = "HIGH"
            elif risk_score >= 40:
                risk_color = "🟡"
                risk_level = "MEDIUM"
            else:
                risk_color = "🟢"
                risk_level = "LOW"
            
            # Get device details
            manufacturer = result.get('manufacturer', 'Unknown')
            model = result.get('model', 'Unknown')
            
            with st.expander(f"{risk_color} {device_ip} - {manufacturer} {model} - Risk: {risk_score} ({risk_level})"):
                # Display vulnerabilities with names
                if vulnerabilities:
                    st.markdown("**🔐 Detected Vulnerabilities:**")
                    for i, vuln in enumerate(vulnerabilities, 1):
                        if isinstance(vuln, dict):
                            # Structured vulnerability data
                            cve_id = vuln.get('cve_id', '')
                            vuln_name = vuln.get('name', '')
                            description = vuln.get('description', '')
                            cvss_score = vuln.get('cvss_score', 0)
                            severity = vuln.get('severity', 'UNKNOWN')
                            
                            # Color code severity
                            if severity == 'CRITICAL':
                                severity_badge = "🔴 CRITICAL"
                            elif severity == 'HIGH':
                                severity_badge = "🟠 HIGH"
                            elif severity == 'MEDIUM':
                                severity_badge = "🟡 MEDIUM"
                            else:
                                severity_badge = "🟢 LOW"
                            
                            st.markdown(f"**{i}. {cve_id if cve_id else vuln_name}** {severity_badge}")
                            if cvss_score > 0:
                                st.markdown(f"   *CVSS Score: {cvss_score}/10*")
                            if description and description != cve_id and description != vuln_name:
                                st.markdown(f"   {description}")
                        else:
                            # Simple string format
                            if isinstance(vuln, str):
                                if 'CVE' in vuln:
                                    st.markdown(f"**{i}. {vuln}**")
                                else:
                                    st.markdown(f"{i}. {vuln}")
                        st.markdown("")  # Add spacing
                else:
                    st.info("No specific vulnerabilities detected")
                
                # Show device technical details
                st.markdown("---")
                st.markdown("**📋 Device Technical Details:**")
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**Manufacturer:** {manufacturer}")
                    st.write(f"**Model:** {model}")
                    st.write(f"**Firmware:** {result.get('firmware_version', result.get('firmware', 'Unknown'))}")
                with col2:
                    st.write(f"**Location:** {result.get('city', 'Unknown')}, {result.get('country', 'Unknown')}")
                    st.write(f"**Country Code:** {result.get('country_code', 'N/A')}")
                    st.write(f"**Device Type:** {result.get('device_type', 'IP Camera')}")
                
                # Show network configuration
                if result.get('open_ports'):
                    st.markdown("**🌐 Open Ports:**")
                    ports_str = ", ".join([f"{p.get('port', p) if isinstance(p, dict) else p}" 
                                          for p in result.get('open_ports', [])])
                    st.code(ports_str)
                
                # Show additional flags
                st.markdown("---")
                st.markdown("**⚠️ Security Flags:**")
                flags = []
                if result.get('rtsp_exposed'):
                    flags.append("📹 RTSP Stream Exposed")
                if result.get('default_creds_risk'):
                    flags.append("🔑 Default Credentials Risk")
                if result.get('outdated_firmware'):
                    flags.append("⚠️ Outdated Firmware")
                if result.get('http_only'):
                    flags.append("🔓 HTTP Only (No HTTPS)")
                
                if flags:
                    for flag in flags:
                        st.markdown(f"- {flag}")
                else:
                    st.success("No major security flags detected")
    
    with tab3:
        # Show only CVE-related vulnerabilities
        st.markdown("#### Critical CVE Vulnerabilities")
        
        cve_found = False
        for result in pentest_results:
            # Handle both database and synthetic data formats
            device_ip = result.get('device_ip', result.get('ip_address', result.get('ip', 'Unknown')))
            
            # Get vulnerabilities from different formats
            vulnerabilities = result.get('vulnerabilities', [])
            issues = result.get('issues', [])
            
            # Collect CVEs
            cves = []
            if vulnerabilities and isinstance(vulnerabilities, list):
                # Synthetic data format with full CVE details
                for vuln in vulnerabilities:
                    if isinstance(vuln, dict):
                        cve_id = vuln.get('cve_id', '')
                        vuln_name = vuln.get('name', '')
                        cvss = vuln.get('cvss_score', 0)
                        severity = vuln.get('severity', 'UNKNOWN')
                        description = vuln.get('description', '')
                        if cve_id:
                            cves.append({
                                'cve_id': cve_id,
                                'name': vuln_name,
                                'cvss': cvss,
                                'severity': severity,
                                'description': description
                            })
            elif issues:
                # Database format - check for CVE strings
                for issue in issues:
                    if isinstance(issue, str) and 'CVE' in issue:
                        cves.append({
                            'cve_id': issue,
                            'name': issue,
                            'cvss': 0,
                            'severity': 'UNKNOWN',
                            'description': issue
                        })
            
            if cves:
                cve_found = True
                manufacturer = result.get('manufacturer', 'Unknown')
                model = result.get('model', 'Unknown')
                
                with st.expander(f"🎯 {device_ip} ({manufacturer} {model}) - {len(cves)} CVE(s) Found"):
                    for idx, cve in enumerate(cves, 1):
                        # Color code by severity
                        severity = cve['severity']
                        if severity == 'CRITICAL':
                            severity_color = "🔴"
                        elif severity == 'HIGH':
                            severity_color = "🟠"
                        elif severity == 'MEDIUM':
                            severity_color = "🟡"
                        else:
                            severity_color = "🟢"
                        
                        st.markdown(f"**{idx}. {cve['cve_id']}** {severity_color} {severity}")
                        st.markdown(f"   **Vulnerability:** {cve['name']}")
                        if cve['cvss'] > 0:
                            st.markdown(f"   **CVSS Score:** {cve['cvss']}/10")
                        if cve['description'] and cve['description'] != cve['cve_id']:
                            with st.container():
                                st.caption(cve['description'])
                        st.markdown("---")
        
        if not cve_found:
            st.info("No CVE vulnerabilities found. Try scanning with 'Fetch Real CVE Data' enabled or upload a dataset with CVE information.")
    
    with tab4:
        # Global CCTV Map Tab
        st.markdown("#### 🌍 Global CCTV Device Map")
        st.markdown("Search for CCTV/DVR devices worldwide using Shodan API")
        
        # Check if search was triggered from sidebar
        auto_search = False
        if st.session_state.get('trigger_global_search', False):
            params = st.session_state.get('global_search_params', {})
            location_input = params.get('location', '') or ''
            model_input = params.get('model', '') or ''
            vendor_input = params.get('vendor') or 'All'
            severity_filter = params.get('severity')
            max_results = params.get('max_results', 50)
            port_input = None
            auto_search = True
            # Show info that search was triggered from sidebar
            st.success("✅ Search triggered from sidebar!")
            st.info(f"🔍 **Search Parameters:**\n\n" + 
                   f"- **Location:** {location_input or 'Any'}\n\n" +
                   f"- **Vendor:** {vendor_input}\n\n" +
                   f"- **Model:** {model_input or 'Any'}\n\n" +
                   f"- **Severity:** {severity_filter or 'All'}\n\n" +
                   f"- **Max Results:** {max_results}")
            # Clear trigger after showing
            st.session_state.trigger_global_search = False
        
        # Always show search controls (when not auto-searching)
        if not auto_search:
            # Search controls
            col1, col2, col3 = st.columns(3)
            
            with col1:
                location_input = st.text_input(
                    "🌎 Location",
                    placeholder="e.g., India, US, Japan, New York",
                    help="Enter country, country code, city, or state"
                )
            
            with col2:
                model_input = st.text_input(
                    "📹 CCTV Model",
                    placeholder="e.g., DS-2CD2032, DH-IPC-HFW",
                    help="Enter specific CCTV model name"
                )
            
            with col3:
                vendor_input = st.selectbox(
                    "🏭 Manufacturer",
                    ["All", "Hikvision", "Dahua", "Axis", "Uniview", "Foscam", "Other"],
                    help="Filter by manufacturer"
                )
            
            # Advanced filters
            with st.expander("🔧 Advanced Filters"):
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    port_input = st.selectbox(
                        "🔌 Port",
                        [None, 554, 37777, 8000, 8080, 80, 443, 23],
                        format_func=lambda x: "All Ports" if x is None else f"Port {x}",
                        help="Filter by specific port number"
                    )
                
                with col2:
                    severity_filter = st.selectbox(
                        "⚠️ Severity",
                        [None, "critical", "high", "medium", "low"],
                        format_func=lambda x: "All Severities" if x is None else x.title(),
                        help="Filter by vulnerability severity"
                    )
                
                with col3:
                    max_results = st.slider(
                        "📊 Max Results",
                        min_value=10,
                        max_value=500,
                        value=100,
                        step=10,
                        help="Maximum number of devices to fetch"
                    )
            
            # Search button
            search_button = st.button("🔍 Search Global CCTV Map", type="primary", use_container_width=True)
        else:
            # Auto-search triggered from sidebar
            search_button = True
        
        if search_button:
            # Validate - at least one parameter must be provided
            has_location = location_input and location_input.strip()
            has_model = model_input and model_input.strip()
            has_vendor = vendor_input and vendor_input != "All"
            
            if not has_location and not has_model and not has_vendor:
                st.warning("⚠️ Please enter at least one search parameter (location, model, or vendor)")
            else:
                with st.spinner("🔍 Searching global CCTV devices via Shodan API..."):
                    try:
                        # Prepare request payload
                        payload = {
                            "location": location_input if location_input else None,
                            "model": model_input if model_input else None,
                            "vendor": vendor_input if vendor_input != "All" else None,
                            "port": port_input,
                            "severity": severity_filter,
                            "max_results": max_results
                        }
                        
                        # Call backend API
                        url = f"{BACKEND_URL}/map/search"
                        st.write(f"🔄 Sending request to: {url}")
                        st.write(f"📦 Payload: {payload}")
                        
                        response = requests.post(url, json=payload, timeout=120)
                        st.write(f"✅ Response Status: {response.status_code}")
                        
                        response.raise_for_status()
                        result = response.json()
                        
                        # Debug output
                        st.write("🔍 **Debug - API Response:**")
                        st.write(f"Status: {result.get('status')}")
                        st.write(f"Map Data Keys: {list(result.get('map_data', {}).keys())}")
                        st.write(f"Markers Count: {len(result.get('map_data', {}).get('markers', []))}")
                        st.write(f"Summary: {result.get('map_data', {}).get('summary', {})}")
                        
                        if result.get("status") == "success":
                            map_data = result.get("map_data", {})
                            markers = map_data.get("markers", [])
                            summary = map_data.get("summary", {})
                            
                            # Check if any devices were found
                            total_devices = summary.get("total_devices", 0)
                            
                            if total_devices == 0:
                                st.warning("⚠️ **No devices found matching your search criteria.**")
                                st.info("""
                                **💡 Suggestions:**
                                - Remove the model filter and search by location/vendor only
                                - Try different countries: US, CN, RU, BR, IN
                                - Use broader vendor search (just select vendor, no location)
                                - Increase max results to 100-200
                                - Check if your Shodan API has query credits remaining
                                """)
                                
                                # Show what was searched
                                st.markdown("**🔍 Search Query Used:**")
                                st.json(result.get('query', {}))
                            else:
                                # Display summary statistics
                                st.markdown("---")
                                st.markdown("#### 📊 Search Results Summary")
                            
                                col1, col2, col3, col4, col5 = st.columns(5)
                                
                                with col1:
                                    st.metric(
                                        "Total Devices",
                                        summary.get("total_devices", 0),
                                        help="Total devices found"
                                    )
                                
                                with col2:
                                    st.metric(
                                        "🔴 Critical",
                                        summary.get("critical_count", 0),
                                        help="Critical severity devices"
                                    )
                                
                                with col3:
                                    st.metric(
                                        "🟠 High",
                                        summary.get("high_count", 0),
                                        help="High severity devices"
                                    )
                                
                                with col4:
                                    st.metric(
                                        "🟡 Medium",
                                        summary.get("medium_count", 0),
                                        help="Medium severity devices"
                                    )
                                
                                with col5:
                                    st.metric(
                                        "Heat Intensity",
                                        summary.get("heat_intensity", "Low"),
                                        help="Risk heat intensity"
                                    )
                                
                                # Additional metrics
                                col1, col2, col3 = st.columns(3)
                                
                                with col1:
                                    st.metric(
                                        "Devices with Coordinates",
                                        summary.get("devices_with_coordinates", 0)
                                    )
                                
                                with col2:
                                    st.metric(
                                        "Total Vulnerabilities",
                                        summary.get("total_vulnerabilities", 0)
                                    )
                                
                                with col3:
                                    st.metric(
                                        "Avg Risk Score",
                                        f"{summary.get('avg_risk_score', 0):.2f}"
                                    )
                                
                                # Create and display map
                                if markers:
                                    st.markdown("---")
                                    st.markdown("#### 🗺️ Global Device Map")
                                    
                                    # Auto-zoom to searched location
                                    if markers:
                                        # Calculate center from all markers for better view
                                        lats = [m['coordinates'][0] for m in markers]
                                        lons = [m['coordinates'][1] for m in markers]
                                        center_lat = sum(lats) / len(lats)
                                        center_lon = sum(lons) / len(lons)
                                        
                                        # Determine zoom level based on coordinate spread
                                        lat_range = max(lats) - min(lats)
                                        lon_range = max(lons) - min(lons)
                                        max_range = max(lat_range, lon_range)
                                        
                                        # Auto-calculate zoom: tighter clusters = higher zoom
                                        if max_range < 1:
                                            zoom = 12  # City level
                                        elif max_range < 5:
                                            zoom = 8   # Regional level
                                        elif max_range < 20:
                                            zoom = 5   # Country level
                                        else:
                                            zoom = 3   # Continental level
                                        
                                        st.info(f"🎯 **Auto-zoomed to searched region**: {location_input or 'Global'} (Zoom level: {zoom})")
                                    else:
                                        center_lat = 20
                                        center_lon = 0
                                        zoom = 2
                                    
                                    m = folium.Map(
                                        location=[center_lat, center_lon],
                                        zoom_start=zoom,
                                        tiles="OpenStreetMap"
                                    )
                                    
                                    # Add markers for each device
                                    for marker in markers:
                                        coords = marker['coordinates']
                                        severity = marker.get('severity', 'unknown')
                                        
                                        # Color code by severity
                                        if severity == 'critical':
                                            color = 'red'
                                            icon = 'exclamation-triangle'
                                        elif severity == 'high':
                                            color = 'orange'
                                            icon = 'warning'
                                        elif severity == 'medium':
                                            color = 'yellow'
                                            icon = 'info-sign'
                                        else:
                                            color = 'green'
                                            icon = 'ok-sign'
                                        
                                        # Format open ports with service names
                                        open_ports = marker.get('open_ports', [])
                                        ports_str = format_ports_with_services(open_ports)
                                        
                                        # Format CVE list
                                        vulns = marker.get('vulns', [])
                                        cve_display = '<br>'.join([f"<span style='color: #dc2626; font-size: 10px;'>• {v}</span>" for v in vulns[:3]])
                                        if len(vulns) > 3:
                                            cve_display += f"<br><span style='font-size: 10px;'>... +{len(vulns)-3} more</span>"
                                        
                                        # Risk rating badge
                                        risk_badges = {
                                            'critical': '<span style="background: #dc2626; color: white; padding: 2px 8px; border-radius: 4px; font-size: 11px;">🔴 CRITICAL</span>',
                                            'high': '<span style="background: #ea580c; color: white; padding: 2px 8px; border-radius: 4px; font-size: 11px;">🟠 HIGH RISK</span>',
                                            'medium': '<span style="background: #f59e0b; color: white; padding: 2px 8px; border-radius: 4px; font-size: 11px;">🟡 MEDIUM</span>',
                                            'low': '<span style="background: #10b981; color: white; padding: 2px 8px; border-radius: 4px; font-size: 11px;">🟢 LOW RISK</span>'
                                        }
                                        risk_badge = risk_badges.get(severity, risk_badges['low'])
                                        
                                        # Create enhanced popup content
                                        popup_html = f"""
                                        <div style='font-family: Arial, sans-serif; min-width: 320px; max-width: 400px;'>
                                            <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 12px; margin: -10px -10px 10px -10px; border-radius: 4px 4px 0 0;'>
                                                <h4 style='margin: 0; color: white; font-size: 14px;'>📹 {marker.get('product', 'Unknown Device')}</h4>
                                                <div style='color: rgba(255,255,255,0.9); font-size: 11px; margin-top: 4px;'>{marker.get('version', 'Unknown Version')}</div>
                                            </div>
                                            
                                            <div style='margin: 10px 0;'>
                                                {risk_badge}
                                                <span style='float: right; background: #f3f4f6; padding: 2px 8px; border-radius: 4px; font-size: 11px;'>Risk: {marker.get('risk_score', 0):.2f}</span>
                                            </div>
                                            
                                            <table style='width: 100%; font-size: 12px; border-collapse: collapse;'>
                                                <tr style='background: #f9fafb;'>
                                                    <td style='padding: 6px; border-bottom: 1px solid #e5e7eb;'><b>🌐 IP Address</b></td>
                                                    <td style='padding: 6px; border-bottom: 1px solid #e5e7eb; font-family: monospace;'>{marker.get('ip_address', 'N/A')}</td>
                                                </tr>
                                                <tr>
                                                    <td style='padding: 6px; border-bottom: 1px solid #e5e7eb;'><b>📍 Location</b></td>
                                                    <td style='padding: 6px; border-bottom: 1px solid #e5e7eb;'>{marker.get('city', 'Unknown')}, {marker.get('country', 'Unknown')}</td>
                                                </tr>
                                                <tr style='background: #f9fafb;'>
                                                    <td style='padding: 6px; border-bottom: 1px solid #e5e7eb;'><b>🔌 Open Ports</b></td>
                                                    <td style='padding: 6px; border-bottom: 1px solid #e5e7eb; font-family: monospace; color: #dc2626;'>{ports_str}</td>
                                                </tr>
                                                <tr>
                                                    <td style='padding: 6px; border-bottom: 1px solid #e5e7eb;'><b>🔒 Protocol</b></td>
                                                    <td style='padding: 6px; border-bottom: 1px solid #e5e7eb;'>{marker.get('protocol', 'Unknown').upper()}</td>
                                                </tr>
                                                <tr style='background: #f9fafb;'>
                                                    <td style='padding: 6px; border-bottom: 1px solid #e5e7eb;'><b>⚠️ CVE Count</b></td>
                                                    <td style='padding: 6px; border-bottom: 1px solid #e5e7eb; font-weight: bold; color: #dc2626;'>{marker.get('cve_count', 0)}</td>
                                                </tr>
                                                <tr>
                                                    <td style='padding: 6px; border-bottom: 1px solid #e5e7eb;'><b>🏢 ISP</b></td>
                                                    <td style='padding: 6px; border-bottom: 1px solid #e5e7eb; font-size: 11px;'>{marker.get('isp', 'Unknown')}</td>
                                                </tr>
                                            </table>
                                            
                                            {f'<div style="margin: 10px 0; padding: 8px; background: #fef2f2; border-left: 3px solid #dc2626; border-radius: 4px;"><div style="font-size: 11px; font-weight: bold; margin-bottom: 4px;">Known Vulnerabilities:</div>{cve_display}</div>' if vulns else ''}
                                            
                                            <div style='margin-top: 12px; padding-top: 10px; border-top: 1px solid #e5e7eb; text-align: center;'>
                                                <button onclick='window.open("http://localhost:8501?device_ip={marker.get('ip_address', '')}", "_blank")' style='background: #667eea; color: white; border: none; padding: 6px 12px; border-radius: 4px; cursor: pointer; font-size: 11px; margin: 2px;'>📊 View Details</button>
                                                <button onclick='alert("Scan initiated for {marker.get('ip_address', '')}")' style='background: #10b981; color: white; border: none; padding: 6px 12px; border-radius: 4px; cursor: pointer; font-size: 11px; margin: 2px;'>🔍 Scan Again</button>
                                            </div>
                                            <div style='text-align: center; margin-top: 6px;'>
                                                <button onclick='window.open("http://localhost:8501?export_device={marker.get('ip_address', '')}", "_blank")' style='background: #f59e0b; color: white; border: none; padding: 6px 12px; border-radius: 4px; cursor: pointer; font-size: 11px; width: 96%;'>📥 Export Report</button>
                                            </div>
                                        </div>
                                        """
                                        
                                        folium.Marker(
                                            location=coords,
                                            popup=folium.Popup(popup_html, max_width=300),
                                            icon=folium.Icon(color=color, icon=icon, prefix='glyphicon'),
                                            tooltip=f"{marker.get('ip_address')} - {marker.get('product')}"
                                        ).add_to(m)
                                    
                                    # Display map
                                    st_folium(m, width=1200, height=600)
                                    
                                    # Device details table
                                    st.markdown("---")
                                    st.markdown("#### 📋 Discovered Devices - Detailed Information")
                                    
                                    # Create DataFrame for device details with more columns
                                    devices_df = pd.DataFrame([
                                        {
                                            "IP Address": m['ip_address'],
                                            "Device Model": m['product'],
                                            "Firmware": m.get('version', 'Unknown'),
                                            "Location": f"{m['city']}, {m['country']}",
                                            "Open Ports/Services": format_ports_with_services(m['open_ports']),
                                            "Protocol": m['protocol'].upper(),
                                            "Risk Score": f"{m['risk_score']:.2f}",
                                            "Risk Level": m['severity'].upper(),
                                            "CVEs": m['cve_count'],
                                            "ISP": m['isp'],
                                            "Organization": m.get('org', 'Unknown')
                                        }
                                        for m in markers
                                    ])
                                    
                                    # Sort by risk score (highest first)
                                    devices_df = devices_df.sort_values('Risk Score', ascending=False)
                                    
                                    # Display with color coding
                                    st.dataframe(
                                        devices_df,
                                        use_container_width=True,
                                        height=400
                                    )
                                    
                                    # Additional statistics
                                    col1, col2, col3 = st.columns(3)
                                    with col1:
                                        st.metric("Unique Manufacturers", devices_df['Device Model'].apply(lambda x: x.split()[0]).nunique())
                                    with col2:
                                        st.metric("Total Open Ports", devices_df['Open Ports/Services'].str.split(', ').str.len().sum())
                                    with col3:
                                        avg_risk = devices_df['Risk Score'].astype(float).mean()
                                        st.metric("Average Risk Score", f"{avg_risk:.2f}")
                                    
                                    # Download button for CSV
                                    csv = devices_df.to_csv(index=False)
                                    st.download_button(
                                        label="📥 Download Device List (CSV)",
                                        data=csv,
                                        file_name=f"global_cctv_map_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                                        mime="text/csv"
                                    )
                                else:
                                    st.warning("⚠️ No devices with GPS coordinates found. Try different search parameters.")
                        else:
                            st.error(f"❌ Search failed: {result.get('message', 'Unknown error')}")
                    
                    except requests.exceptions.Timeout:
                        st.error("⏱️ Search timed out. Try reducing max_results or narrowing search criteria.")
                    except requests.exceptions.RequestException as e:
                        st.error(f"❌ Network error: {str(e)}")
                    except Exception as e:
                        st.error(f"❌ Error: {str(e)}")
        else:
            # Show API info when not searching
            st.info("💡 **Tip:** Enter a location (country/city) or CCTV model to discover devices worldwide. Uses Shodan API for real-time global scanning.")
            
            # Show example searches
            with st.expander("📖 Example Searches"):
                st.markdown("""
                **By Location:**
                - `India` - Find all CCTV devices in India
                - `United States` or `US` - Devices in USA
                - `Japan` or `JP` - Devices in Japan
                - `New York, US` - Devices in New York City
                
                **By Model:**
                - `DS-2CD2032` - Hikvision specific model
                - `DH-IPC-HFW` - Dahua specific model
                
                **Combined Search:**
                - Location: `Singapore`, Vendor: `Hikvision`
                - Location: `Germany`, Port: `554` (RTSP)
                - Model: `DS-2CD`, Severity: `critical`
                
                **Note:** Requires valid Shodan API key configured in `config/settings.json`
                """)
else:
    st.info("ℹ️ No vulnerability data available. Use the control panel to scan networks or upload a dataset.")


# ML predictions with enhanced visualization
st.markdown("---")
st.markdown("### 🤖 AI-Powered Risk Predictions")
if predictions:
    df_preds = pd.DataFrame(predictions)
    
    # Show prediction statistics
    if "predicted_risk_level" in df_preds.columns:
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.markdown("#### 📊 Predicted Risk Levels")
            level_counts = df_preds["predicted_risk_level"].value_counts()
            
            # Create colorful pie chart
            fig = px.pie(
                values=level_counts.values,
                names=level_counts.index,
                color_discrete_sequence=['#dc2626', '#ea580c', '#f59e0b', '#10b981']
            )
            fig.update_traces(textposition='inside', textinfo='percent+label')
            fig.update_layout(height=300)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.markdown("#### 📋 Prediction Details")
            st.dataframe(
                df_preds.fillna("").astype(str), 
                use_container_width=True,
                height=300
            )
    else:
        st.dataframe(df_preds.fillna("").astype(str), use_container_width=True)
else:
    st.info("ℹ️ No ML predictions available. Click 'Run ML Predictions' in the control panel after scanning devices.")


