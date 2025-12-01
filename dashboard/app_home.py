"""Main Landing Page - Navigation Hub"""

import streamlit as st
import requests

# Page config
st.set_page_config(
    page_title="Cyber Sankalp - CCTV VAPT",
    page_icon="🎥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 50px;
        border-radius: 20px;
        color: white;
        text-align: center;
        margin-bottom: 30px;
        box-shadow: 0 8px 20px rgba(102, 126, 234, 0.4);
    }
    
    .main-header h1 {
        font-size: 3em;
        margin-bottom: 10px;
        font-weight: 700;
    }
    
    .main-header h2 {
        font-size: 1.5em;
        font-weight: 400;
        opacity: 0.95;
    }
    
    .main-header p {
        font-size: 1.1em;
        opacity: 0.9;
        margin-top: 10px;
    }
    
    .nav-card {
        background: linear-gradient(145deg, #1e293b 0%, #0f172a 100%);
        padding: 35px;
        border-radius: 20px;
        box-shadow: 0 8px 16px rgba(0,0,0,0.4);
        text-align: center;
        transition: all 0.3s ease;
        cursor: pointer;
        border: 2px solid #334155;
        height: 100%;
    }
    
    .nav-card:hover {
        transform: translateY(-10px);
        border-color: #667eea;
        box-shadow: 0 12px 24px rgba(102, 126, 234, 0.6);
        background: linear-gradient(145deg, #1e293b 0%, #1e293b 100%);
    }
    
    .nav-icon {
        font-size: 56px;
        margin-bottom: 20px;
        display: block;
    }
    
    .nav-title {
        font-size: 1.4em;
        font-weight: 700;
        color: #f1f5f9;
        margin-bottom: 12px;
    }
    
    .nav-desc {
        font-size: 0.95em;
        color: #cbd5e1;
        line-height: 1.6;
    }
    
    .feature-badge {
        display: inline-block;
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        color: white;
        padding: 8px 18px;
        border-radius: 25px;
        font-size: 0.85em;
        margin: 5px;
        font-weight: 600;
        box-shadow: 0 2px 8px rgba(16, 185, 129, 0.3);
    }
    
    .feature-section {
        background: #1e293b;
        padding: 30px;
        border-radius: 15px;
        margin: 15px 0;
        border: 1px solid #334155;
    }
    
    .feature-section h3 {
        color: #667eea;
        font-size: 1.3em;
        margin-bottom: 15px;
    }
    
    /* Metric Cards on Home */
    .home-metric {
        background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
        padding: 25px;
        border-radius: 15px;
        text-align: center;
        border: 2px solid #334155;
        box-shadow: 0 4px 12px rgba(0,0,0,0.3);
    }
    
    .home-metric-value {
        font-size: 2.5em;
        font-weight: bold;
        color: #667eea;
        margin: 10px 0;
    }
    
    .home-metric-label {
        font-size: 0.9em;
        color: #94a3b8;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
<div class="main-header">
    <h1>🎥 Cyber Sankalp</h1>
    <h2>Automated CCTV VAPT Platform</h2>
    <p>Real-time Posture Monitoring & Security Assessment</p>
</div>
""", unsafe_allow_html=True)

# Quick stats - fetched from backend
@st.cache_data(ttl=30)
def fetch_overview():
    try:
        response = requests.get("http://127.0.0.1:8000/overview", timeout=5)
        return response.json() if response.status_code == 200 else {}
    except:
        return {}

overview_data = fetch_overview()

col1, col2, col3, col4 = st.columns(4)

with col1:
    total_devices = overview_data.get('total_devices', 0)
    st.markdown(f"""
    <div class="home-metric">
        <div style="font-size: 2em;">🎥</div>
        <div class="home-metric-value">{total_devices}</div>
        <div class="home-metric-label">Total Devices</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    online_devices = overview_data.get('online_devices', 0)
    st.markdown(f"""
    <div class="home-metric">
        <div style="font-size: 2em;">🟢</div>
        <div class="home-metric-value">{online_devices}</div>
        <div class="home-metric-label">Online</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    vulnerable_devices = overview_data.get('vulnerable_devices', 0)
    st.markdown(f"""
    <div class="home-metric">
        <div style="font-size: 2em;">⚠️</div>
        <div class="home-metric-value">{vulnerable_devices}</div>
        <div class="home-metric-label">Vulnerable</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown("""
    <div class="home-metric">
        <div style="font-size: 2em;">🔍</div>
        <div class="home-metric-value">0</div>
        <div class="home-metric-label">Total Scans</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br><br>", unsafe_allow_html=True)

# Navigation cards
st.markdown("## 🧭 Navigate Platform")

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("🔍", key="discovery", use_container_width=True):
        st.switch_page("pages/2_🔍_Device_Discovery.py")
    st.markdown("""
    <div class="nav-card">
        <div class="nav-icon">🔍</div>
        <div class="nav-title">Device Discovery</div>
        <div class="nav-desc">Dashboard overview + full device table with scanning, filtering, and export</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    if st.button("🌍", key="global", use_container_width=True):
        st.switch_page("pages/3_🌍_Global_Radar.py")
    st.markdown("""
    <div class="nav-card">
        <div class="nav-icon">🌍</div>
        <div class="nav-title">Global Radar</div>
        <div class="nav-desc">Full-screen map view with worldwide device search via Shodan API</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    if st.button("⏰", key="scans", use_container_width=True):
        st.switch_page("pages/4_⏰_Scheduled_Scans.py")
    st.markdown("""
    <div class="nav-card">
        <div class="nav-icon">⏰</div>
        <div class="nav-title">Scheduled Scans</div>
        <div class="nav-desc">Manage past and future scans with timeline graphs and statistics</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("⚠️", key="risk", use_container_width=True):
        st.switch_page("pages/5_⚠️_Risk_Management.py")
    st.markdown("""
    <div class="nav-card">
        <div class="nav-icon">⚠️</div>
        <div class="nav-title">Risk Management</div>
        <div class="nav-desc">CVE heatmap, firmware age analysis, vendor risk metrics, and high-risk IPs</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="nav-card">
        <div class="nav-icon">⚙️</div>
        <div class="nav-title">Settings</div>
        <div class="nav-desc">Configure API keys, scan parameters, notifications, and preferences</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("")

st.markdown("---")

# Features section
st.markdown("## ✨ Platform Features")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    <div class="feature-section">
        <h3>🔍 Discovery</h3>
        <p style="color: #cbd5e1; line-height: 1.8;">
            • Network range scanning<br>
            • Vendor-specific search<br>
            • Global Shodan integration<br>
            • Real-time device detection
        </p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="feature-section">
        <h3>🛡️ Security</h3>
        <p style="color: #cbd5e1; line-height: 1.8;">
            • CVE vulnerability lookup<br>
            • ML-powered risk scoring<br>
            • Firmware analysis<br>
            • Penetration testing
        </p>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="feature-section">
        <h3>📊 Analytics</h3>
        <p style="color: #cbd5e1; line-height: 1.8;">
            • Interactive visualizations<br>
            • Trend analysis<br>
            • Geographic mapping<br>
            • Export & reporting
        </p>
    </div>
    """, unsafe_allow_html=True)

# Quick actions
st.markdown("---")
st.markdown("## 🚀 Quick Actions")

col1, col2, col3, col4 = st.columns(4)

with col1:
    if st.button("🔍 Quick Scan", type="primary", use_container_width=True):
        st.switch_page("pages/2_🔍_Device_Discovery.py")

with col2:
    if st.button("🌍 Global Search", use_container_width=True):
        st.switch_page("pages/3_🌍_Global_Radar.py")

with col3:
    if st.button("📊 View Dashboard", use_container_width=True):
        st.switch_page("pages/2_🔍_Device_Discovery.py")

with col4:
    if st.button("⚠️ Risk Analysis", use_container_width=True):
        st.switch_page("pages/5_⚠️_Risk_Management.py")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #94a3b8; padding: 20px;'>
    <p><b>Cyber Sankalp CCTV VAPT Platform</b> | Real-time Security Assessment</p>
    <p style='font-size: 12px;'>Powered by Shodan API, ML Risk Scoring & CVE Database</p>
</div>
""", unsafe_allow_html=True)
