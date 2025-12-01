"""Device Discovery Page - Dashboard + Full device table with search, filter, and actions"""

import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
from datetime import datetime
import time

# Page config
st.set_page_config(
    page_title="Device Discovery - CCTV VAPT",
    page_icon="🔍",
    layout="wide"
)

# Backend URL
BACKEND_URL = "http://127.0.0.1:8000"

# Custom CSS
st.markdown("""
<style>
    /* Metric Cards */
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 25px;
        border-radius: 15px;
        color: white;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
        transition: transform 0.3s ease;
    }
    
    .metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
    }
    
    .metric-value {
        font-size: 2.5em;
        font-weight: bold;
        margin: 10px 0;
    }
    
    .metric-label {
        font-size: 0.9em;
        opacity: 0.9;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    .metric-icon {
        font-size: 2em;
        opacity: 0.8;
    }
    
    /* Chart Cards */
    .chart-card {
        background: #1e293b;
        padding: 20px;
        border-radius: 15px;
        box-shadow: 0 4px 10px rgba(0, 0, 0, 0.5);
        margin-bottom: 20px;
        border: 1px solid #334155;
    }
    
    .chart-title {
        font-size: 1.2em;
        font-weight: 600;
        color: #f1f5f9;
        margin-bottom: 15px;
        padding-bottom: 10px;
        border-bottom: 2px solid #667eea;
    }
    
    /* Table Styling */
    .dataframe {
        border-radius: 10px;
        overflow: hidden;
    }
    
    /* Buttons */
    .stButton>button {
        border-radius: 10px;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
    }
    
    /* Scan Controls */
    .scan-section {
        background: #1e293b;
        padding: 25px;
        border-radius: 15px;
        margin: 20px 0;
        border: 1px solid #334155;
    }
</style>
""", unsafe_allow_html=True)

# Initialize all session states
if 'upload_in_progress' not in st.session_state:
    st.session_state.upload_in_progress = False
if 'last_uploaded_file' not in st.session_state:
    st.session_state.last_uploaded_file = None
if 'data_source' not in st.session_state:
    st.session_state.data_source = None  # Can be 'dataset', 'ip_scan', or None
if 'show_dashboard' not in st.session_state:
    st.session_state.show_dashboard = False
if 'clearing_in_progress' not in st.session_state:
    st.session_state.clearing_in_progress = False

# Header with Clear Dashboard button
col_title, col_clear = st.columns([3, 1])
with col_title:
    st.title("🔍 Device Discovery & Dashboard")
    st.markdown("**Real-time CCTV Security Posture**")
with col_clear:
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("🗑️ Clear Dashboard", type="secondary", use_container_width=True, disabled=st.session_state.clearing_in_progress):
        try:
            st.session_state.clearing_in_progress = True
            with st.spinner("Clearing all data..."):
                # Clear database
                response = requests.delete(f"{BACKEND_URL}/devices/clear", timeout=10)
                if response.status_code == 200:
                    # Reset all session states
                    st.session_state.data_source = None
                    st.session_state.show_dashboard = False
                    st.session_state.last_uploaded_file = None
                    # Clear all caches
                    st.cache_data.clear()
                    st.success("✅ Dashboard cleared successfully!")
                    time.sleep(1)
                    st.session_state.clearing_in_progress = False
                    st.rerun()
                else:
                    st.error(f"Failed to clear database: {response.text}")
                    st.session_state.clearing_in_progress = False
        except Exception as e:
            st.error(f"Error clearing dashboard: {str(e)}")
            st.session_state.clearing_in_progress = False

# File Upload Section
st.markdown("## 📤 Upload Dataset")
st.markdown('<div class="scan-section">', unsafe_allow_html=True)

uploaded_file = st.file_uploader(
    "Upload CSV/JSON file containing device data",
    type=['csv', 'json'],
    help="Upload a dataset file to populate the dashboard with device information",
    disabled=st.session_state.upload_in_progress,
    key='file_uploader'
)

if uploaded_file is not None and not st.session_state.upload_in_progress:
    # Check if this is a new file (not already processed)
    file_id = f"{uploaded_file.name}_{uploaded_file.size}"
    
    if st.session_state.last_uploaded_file != file_id:
        try:
            st.session_state.upload_in_progress = True
            
            with st.spinner(f"⏳ Processing {uploaded_file.name}... Please wait, this may take a moment."):
                # Prepare file for upload
                files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                
                response = requests.post(
                    f"{BACKEND_URL}/upload/vulnerability-dataset",
                    files=files,
                    timeout=120
                )
                
                if response.status_code == 200:
                    result = response.json()
                    st.session_state.last_uploaded_file = file_id
                    st.session_state.data_source = 'dataset'  # Mark data source
                    st.session_state.show_dashboard = True  # Enable dashboard display
                    
                    # Display comprehensive upload summary
                    st.success(f"✅ **Upload Successful!**")
                    
                    # File Information
                    file_info = result.get('file_info', {})
                    st.markdown(f"**📄 File:** {file_info.get('filename', 'Unknown')} ({file_info.get('file_type', 'Unknown')})")
                    
                    # Processing Summary
                    proc = result.get('processing_summary', {})
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Devices Imported", proc.get('devices_inserted', 0))
                    with col2:
                        st.metric("Vulnerabilities", proc.get('total_vulnerabilities', 0))
                    with col3:
                        st.metric("CVEs Found", proc.get('unique_cves', 0))
                    with col4:
                        st.metric("Failed Records", proc.get('failed_records', 0))
                    
                    # Risk Analysis
                    risk = result.get('risk_analysis', {})
                    st.markdown("### 🎯 Risk Analysis")
                    rcol1, rcol2, rcol3, rcol4 = st.columns(4)
                    with rcol1:
                        st.metric("Avg Risk Score", f"{risk.get('average_risk_score', 0)}/100")
                    with rcol2:
                        st.metric("🔴 Critical", risk.get('risk_distribution', {}).get('Critical', 0))
                    with rcol3:
                        st.metric("🟠 High", risk.get('risk_distribution', {}).get('High', 0))
                    with rcol4:
                        st.metric("🟡 Medium", risk.get('risk_distribution', {}).get('Medium', 0))
                    
                    # Geographical & Device Analysis
                    geo = result.get('geographical_distribution', {})
                    dev = result.get('device_analysis', {})
                    net = result.get('network_analysis', {})
                    
                    gcol1, gcol2 = st.columns(2)
                    with gcol1:
                        st.markdown("**🌍 Geographical Distribution**")
                        st.write(f"Total Countries: {geo.get('total_countries', 0)}")
                        top_countries = geo.get('top_countries', [])
                        if top_countries:
                            for country in top_countries[:3]:
                                st.write(f"• {country['country']}: {country['count']} devices")
                    
                    with gcol2:
                        st.markdown("**🏢 Top Manufacturers**")
                        st.write(f"Total Manufacturers: {dev.get('total_manufacturers', 0)}")
                        top_mfg = dev.get('top_manufacturers', [])
                        if top_mfg:
                            for mfg in top_mfg[:3]:
                                st.write(f"• {mfg['manufacturer']}: {mfg['count']} devices")
                    
                    # Network & Vulnerability Details
                    vcol1, vcol2 = st.columns(2)
                    with vcol1:
                        st.markdown("**🔌 Network Analysis**")
                        st.write(f"Unique Open Ports: {net.get('total_unique_ports', 0)}")
                        top_ports = net.get('top_open_ports', [])
                        if top_ports:
                            st.write("Top Ports:")
                            for port in top_ports[:5]:
                                st.write(f"• Port {port['port']}: {port['count']} devices")
                    
                    with vcol2:
                        st.markdown("**🛡️ Top CVEs Detected**")
                        vuln = result.get('vulnerability_details', {})
                        cves = vuln.get('cves_found', [])
                        if cves:
                            for cve in cves[:5]:
                                severity_color = {
                                    'CRITICAL': '🔴',
                                    'HIGH': '🟠',
                                    'MEDIUM': '🟡',
                                    'LOW': '🟢'
                                }.get(cve.get('severity', 'MEDIUM'), '⚪')
                                st.write(f"{severity_color} {cve.get('cve_id', 'N/A')} (CVSS: {cve.get('cvss_score', 'N/A')})")
                        else:
                            st.write("No CVEs found")
                    
                    st.cache_data.clear()
                    st.session_state.upload_in_progress = False
                    
                    # Auto refresh after 3 seconds
                    time.sleep(3)
                    st.rerun()
                else:
                    st.error(f"❌ Upload failed: {response.text}")
                    st.session_state.upload_in_progress = False
        
        except Exception as e:
            st.error(f"❌ Error processing file: {str(e)}")
            st.session_state.upload_in_progress = False

if st.session_state.upload_in_progress:
    st.warning("⏳ Upload in progress... Please wait.")

st.markdown('</div>', unsafe_allow_html=True)
st.markdown("<br>", unsafe_allow_html=True)

# IP Scan Section
st.markdown("## 🔍 IP Address / Range Scan")
st.markdown('<div class="scan-section">', unsafe_allow_html=True)

col1, col2 = st.columns([3, 1])
with col1:
    ip_input = st.text_input(
        "Enter IP Address or Range",
        placeholder="e.g., 192.168.1.1 or 192.168.1.0/24",
        help="Enter a single IP address or CIDR range to scan"
    )
with col2:
    st.markdown("<br>", unsafe_allow_html=True)
    scan_button = st.button("🔍 Scan Network", type="primary", use_container_width=True)

if scan_button and ip_input:
    with st.spinner(f"Scanning {ip_input}..."):
        try:
            # Clear previous data before new scan
            requests.delete(f"{BACKEND_URL}/devices/clear", timeout=10)
            st.cache_data.clear()
            
            # Determine if it's a single IP or range
            is_single_ip = '/' not in ip_input and '-' not in ip_input
            
            # Perform scan
            if is_single_ip:
                # Single IP scan
                response = requests.post(
                    f"{BACKEND_URL}/scan/single-ip",
                    json={"ip_address": ip_input, "use_cve_api": True},
                    timeout=120
                )
            else:
                # IP range scan
                response = requests.post(
                    f"{BACKEND_URL}/scan/ip-range",
                    json={"ip_range": ip_input, "use_cve_api": True},
                    timeout=120
                )
            
            if response.status_code == 200:
                result = response.json()
                st.session_state.data_source = 'ip_scan'  # Mark data source
                st.session_state.show_dashboard = True  # Enable dashboard display
                
                # Display scan results
                if is_single_ip:
                    if result.get('is_cctv', True):
                        st.success(f"✅ {result.get('message', 'Scan completed!')}")
                    else:
                        st.warning(f"⚠️ {result.get('message', 'Device found but not a CCTV')}")
                else:
                    devices_found = result.get('cctv_devices_found', 0)
                    st.success(f"✅ Scan completed! Found {devices_found} CCTV devices")
                
                time.sleep(1)
                st.rerun()
            else:
                st.error(f"Scan failed: {response.text}")
        except Exception as e:
            st.error(f"Error during scan: {str(e)}")

st.markdown('</div>', unsafe_allow_html=True)
st.markdown("<br>", unsafe_allow_html=True)

# Fetch data for dashboard (only if data exists)
@st.cache_data(ttl=30)
def fetch_overview():
    try:
        response = requests.get(f"{BACKEND_URL}/overview", timeout=10)
        return response.json() if response.status_code == 200 else {}
    except:
        return {}

@st.cache_data(ttl=30)
def fetch_devices():
    try:
        response = requests.get(f"{BACKEND_URL}/devices", timeout=10)
        return response.json() if response.status_code == 200 else []
    except:
        return []

# Only fetch and display data if dashboard should be shown
if st.session_state.show_dashboard and st.session_state.data_source:
    overview = fetch_overview()
    all_devices = fetch_devices()
    
    # Check if there's actually data to display
    has_data = all_devices and len(all_devices) > 0
else:
    overview = {}
    all_devices = []
    has_data = False

# Dashboard Overview Section - Only show if has data
if has_data:
    # Display data source indicator
    source_icon = "📤" if st.session_state.data_source == 'dataset' else "🔍"
    source_text = "Dataset Upload" if st.session_state.data_source == 'dataset' else "IP Scan"
    st.info(f"{source_icon} **Data Source:** {source_text}")
    
    st.markdown("## 📊 Security Dashboard")
    
    # High-level metrics with custom styling
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        total_devices = overview.get('total_devices', len(all_devices))
        st.markdown(f"""
        <div class="metric-card" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);">
            <div class="metric-icon">🎥</div>
            <div class="metric-value">{total_devices}</div>
            <div class="metric-label">Total Devices</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        online = overview.get('online_devices', 0)
        total = overview.get('total_devices', 1) or 1
        percentage = f"{(online/total*100):.1f}%" if total > 0 else "0%"
        st.markdown(f"""
        <div class="metric-card" style="background: linear-gradient(135deg, #10b981 0%, #059669 100%);">
            <div class="metric-icon">🟢</div>
            <div class="metric-value">{online}</div>
            <div class="metric-label">Online ({percentage})</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        vulnerable = overview.get('vulnerable_devices', 0)
        vuln_percentage = f"{(vulnerable/total*100):.1f}%" if total > 0 else "0%"
        st.markdown(f"""
        <div class="metric-card" style="background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);">
            <div class="metric-icon">⚠️</div>
            <div class="metric-value">{vulnerable}</div>
            <div class="metric-label">Vulnerable ({vuln_percentage})</div>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        # Fetch CVE count from vulnerabilities endpoint
        try:
            response = requests.get(f"{BACKEND_URL}/vulnerabilities", timeout=10)
            cve_count = len(response.json()) if response.status_code == 200 else 0
        except:
            cve_count = 0
        
        st.markdown(f"""
        <div class="metric-card" style="background: linear-gradient(135deg, #dc2626 0%, #991b1b 100%);">
            <div class="metric-icon">🛡️</div>
            <div class="metric-value">{cve_count}</div>
            <div class="metric-label">Total CVEs</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Charts section
    df = pd.DataFrame(all_devices)
    
    st.markdown("### 📈 Analytics Overview")
    
    # Row 1: Severity Distribution & Port Distribution
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown('<div class="chart-card">', unsafe_allow_html=True)
        st.markdown('<div class="chart-title">🎯 Severity Distribution</div>', unsafe_allow_html=True)
        severity_data = df['severity'].value_counts() if 'severity' in df.columns else pd.Series()
        
        if not severity_data.empty:
            colors = {
                'critical': '#dc2626',
                'high': '#ea580c',
                'medium': '#f59e0b',
                'low': '#10b981',
                'safe': '#06b6d4'
            }
            
            fig = go.Figure(data=[go.Pie(
                labels=severity_data.index,
                values=severity_data.values,
                hole=0.4,
                marker=dict(colors=[colors.get(s.lower(), '#6b7280') for s in severity_data.index]),
                textinfo='label+percent',
                hovertemplate='<b>%{label}</b><br>Count: %{value}<br>Percentage: %{percent}<extra></extra>'
            )])
            
            fig.update_layout(
                showlegend=True,
                height=350,
                margin=dict(t=10, b=10, l=10, r=10),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#f1f5f9', size=12),
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=-0.2,
                    xanchor="center",
                    x=0.5
                )
            )
            
            st.plotly_chart(fig, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.info("No severity data available")
            st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="chart-card">', unsafe_allow_html=True)
        st.markdown('<div class="chart-title">🔌 Port Distribution</div>', unsafe_allow_html=True)
        
        if 'open_ports' in df.columns:
            all_ports = []
            for ports in df['open_ports']:
                if isinstance(ports, list):
                    all_ports.extend(ports)
                elif isinstance(ports, str):
                    try:
                        all_ports.extend([int(p.strip()) for p in ports.split(',') if p.strip().isdigit()])
                    except:
                        pass
            
            if all_ports:
                port_counts = pd.Series(all_ports).value_counts().head(10)
                
                port_names = {
                    80: "HTTP", 443: "HTTPS", 554: "RTSP", 
                    37777: "DVR", 8000: "HTTP-Alt", 8080: "HTTP-Proxy",
                    23: "Telnet", 21: "FTP", 22: "SSH"
                }
                
                labels = [f"{port} ({port_names.get(port, 'Unknown')})" for port in port_counts.index]
                
                fig = go.Figure(data=[go.Bar(
                    x=labels,
                    y=port_counts.values,
                    marker=dict(
                        color=port_counts.values,
                        colorscale='Viridis',
                        showscale=False
                    ),
                    text=port_counts.values,
                    textposition='auto',
                    hovertemplate='<b>%{x}</b><br>Devices: %{y}<extra></extra>'
                )])
                
                fig.update_layout(
                    xaxis_title="Port",
                    yaxis_title="Device Count",
                    height=350,
                    showlegend=False,
                    margin=dict(t=10, b=10, l=10, r=10),
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='#f1f5f9'),
                    xaxis=dict(gridcolor='#334155'),
                    yaxis=dict(gridcolor='#334155')
                )
                
                st.plotly_chart(fig, use_container_width=True)
                st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.info("No port data available")
                st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.info("No port data available")
            st.markdown('</div>', unsafe_allow_html=True)
    
    # Row 2: Device Vendors & Geo Distribution
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown('<div class="chart-card">', unsafe_allow_html=True)
        st.markdown('<div class="chart-title">🏭 Device Vendors</div>', unsafe_allow_html=True)
        
        if 'manufacturer' in df.columns or 'vendor' in df.columns:
            vendor_col = 'manufacturer' if 'manufacturer' in df.columns else 'vendor'
            vendor_data = df[vendor_col].value_counts().head(8)
            
            fig = go.Figure(data=[go.Pie(
                labels=vendor_data.index,
                values=vendor_data.values,
                textinfo='label+percent',
                hovertemplate='<b>%{label}</b><br>Devices: %{value}<br>%{percent}<extra></extra>'
            )])
            
            fig.update_layout(
                showlegend=True,
                height=350,
                margin=dict(t=10, b=10, l=10, r=10),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#f1f5f9', size=12),
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=-0.2,
                    xanchor="center",
                    x=0.5
                )
            )
            
            st.plotly_chart(fig, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.info("No vendor data available")
            st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="chart-card">', unsafe_allow_html=True)
        st.markdown('<div class="chart-title">🌍 Geographic Distribution</div>', unsafe_allow_html=True)
        
        if 'country' in df.columns:
            geo_data = df['country'].value_counts().head(10)
            
            fig = go.Figure(data=[go.Bar(
                x=geo_data.index,
                y=geo_data.values,
                marker=dict(
                    color='#667eea',
                    line=dict(color='#764ba2', width=2)
                ),
                text=geo_data.values,
                textposition='auto',
                hovertemplate='<b>%{x}</b><br>Devices: %{y}<extra></extra>'
            )])
            
            fig.update_layout(
                xaxis_title="Country",
                yaxis_title="Device Count",
                height=350,
                showlegend=False,
                margin=dict(t=10, b=10, l=10, r=10),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#f1f5f9'),
                xaxis=dict(gridcolor='#334155'),
                yaxis=dict(gridcolor='#334155')
            )
            
            st.plotly_chart(fig, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.info("No geographic data available")
            st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

# Device Discovery Section
st.markdown("## 🔍 Network Scanning")
st.markdown('<div class="scan-section">', unsafe_allow_html=True)

# Scan controls and Clear button
col1, col2, col3, col4, col5 = st.columns([2.5, 2, 2, 1, 1])

with col1:
    scan_type = st.selectbox(
        "Scan Type",
        ["Network Range", "Single IP", "Vendor Search"],
        key="scan_type"
    )

with col2:
    if scan_type == "Network Range":
        scan_input = st.text_input("IP Range", "192.168.1.0/24", key="ip_range")
    elif scan_type == "Single IP":
        scan_input = st.text_input("IP Address", "192.168.1.100", key="single_ip")
    else:
        scan_input = st.selectbox("Vendor", ["Hikvision", "Dahua", "Axis", "Uniview", "Foscam"], key="vendor")

with col3:
    use_cve = st.checkbox("Enable CVE Lookup", value=True)

with col4:
    st.write("")
    st.write("")
    if st.button("🚀 Start Scan", type="primary", use_container_width=True):
        with st.spinner("Scanning..."):
            try:
                # Clear previous data before new scan
                requests.delete(f"{BACKEND_URL}/devices/clear", timeout=10)
                st.cache_data.clear()
                
                if scan_type == "Network Range":
                    payload = {"ip_range": scan_input, "use_cve_api": use_cve}
                    response = requests.post(f"{BACKEND_URL}/scan/ip-range", json=payload, timeout=120)
                    if response.status_code == 200:
                        result = response.json()
                        devices_found = result.get('cctv_devices_found', 0)
                        st.session_state.data_source = 'ip_scan'
                        st.session_state.show_dashboard = True
                        st.success(f"✅ Scan completed! Found {devices_found} CCTV devices")
                        st.rerun()
                    else:
                        st.error(f"❌ Scan failed: {response.text}")
                        
                elif scan_type == "Single IP":
                    payload = {"ip_address": scan_input, "use_cve_api": use_cve}
                    response = requests.post(f"{BACKEND_URL}/scan/single-ip", json=payload, timeout=60)
                    if response.status_code == 200:
                        result = response.json()
                        st.session_state.data_source = 'ip_scan'
                        st.session_state.show_dashboard = True
                        if result.get('is_cctv', True):
                            st.success(f"✅ {result.get('message', 'Scan completed!')}")
                        else:
                            st.warning(f"⚠️ {result.get('message', 'Device found but not a CCTV')}")
                        st.rerun()
                    else:
                        st.error(f"❌ Scan failed: {response.text}")
                        
                else:  # By Manufacturer
                    payload = {"manufacturer": scan_input, "ip_range": "192.168.1.0/24"}
                    response = requests.post(f"{BACKEND_URL}/scan/by-manufacturer", json=payload, timeout=90)
                    if response.status_code == 200:
                        result = response.json()
                        st.session_state.data_source = 'ip_scan'
                        st.session_state.show_dashboard = True
                        st.success(f"✅ Scan completed! Found {result.get('devices_found', 0)} devices")
                        st.rerun()
                    else:
                        st.error(f"❌ Scan failed: {response.text}")
                        
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")

with col5:
    st.write("")
    st.write("")
    if st.button("🗑️ Clear", type="secondary", use_container_width=True, help="Clear all devices and reset dashboard"):
        if st.session_state.get('confirm_clear', False):
            with st.spinner("Clearing data..."):
                try:
                    response = requests.delete(f"{BACKEND_URL}/devices/clear", timeout=30)
                    if response.status_code == 200:
                        st.cache_data.clear()
                        st.success("✅ Dashboard cleared successfully!")
                        st.session_state.confirm_clear = False
                        st.rerun()
                    else:
                        st.error(f"❌ Clear failed: {response.text}")
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
        else:
            st.session_state.confirm_clear = True
            st.warning("⚠️ Click again to confirm deletion of all devices")

st.markdown('</div>', unsafe_allow_html=True)
st.markdown("<br>", unsafe_allow_html=True)

# Device table
st.markdown("### 📋 Device Inventory")
devices = all_devices

if devices and len(devices) > 0:
    df = pd.DataFrame(devices)
    
    # Filters
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        search_query = st.text_input("🔎 Search", placeholder="IP, vendor, model...", key="search")
    
    with col2:
        severity_filter = st.multiselect(
            "Severity",
            options=["Critical", "High", "Medium", "Low", "Safe"],
            default=[],
            key="severity_filter"
        )
    
    with col3:
        status_filter = st.multiselect(
            "Status",
            options=df['status'].unique().tolist() if 'status' in df.columns else [],
            default=[],
            key="status_filter"
        )
    
    with col4:
        vendor_filter = st.multiselect(
            "Vendor",
            options=df['manufacturer'].unique().tolist() if 'manufacturer' in df.columns else [],
            default=[],
            key="vendor_filter"
        )
    
    # Apply filters
    filtered_df = df.copy()
    
    if search_query:
        mask = df.astype(str).apply(lambda x: x.str.contains(search_query, case=False, na=False)).any(axis=1)
        filtered_df = filtered_df[mask]
    
    if severity_filter:
        filtered_df = filtered_df[filtered_df['severity'].str.title().isin(severity_filter)]
    
    if status_filter:
        filtered_df = filtered_df[filtered_df['status'].isin(status_filter)]
    
    if vendor_filter:
        filtered_df = filtered_df[filtered_df['manufacturer'].isin(vendor_filter)]
    
    # Display stats
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Devices", len(df))
    with col2:
        st.metric("Filtered Results", len(filtered_df))
    with col3:
        vulnerable = len(filtered_df[filtered_df['severity'].str.lower().isin(['critical', 'high'])]) if 'severity' in filtered_df.columns else 0
        st.metric("Vulnerable", vulnerable)
    with col4:
        online = len(filtered_df[filtered_df['status'] == 'online']) if 'status' in filtered_df.columns else 0
        st.metric("Online", online)
    
    st.markdown("---")
    
    # Prepare display columns
    display_cols = ['ip_address', 'manufacturer', 'model_number', 'firmware_version', 'vulnerabilities_count', 'risk_score', 'severity', 'status', 'country']
    display_cols = [col for col in display_cols if col in filtered_df.columns]
    
    # Add CVE count column if available
    if 'known_cve_count' in filtered_df.columns and 'vulnerabilities_count' not in filtered_df.columns:
        filtered_df['vulnerabilities_count'] = filtered_df['known_cve_count']
    
    # Rename columns for display
    column_config = {
        'ip_address': st.column_config.TextColumn('IP Address', width='medium'),
        'manufacturer': st.column_config.TextColumn('Vendor', width='medium'),
        'model_number': st.column_config.TextColumn('Model', width='medium'),
        'firmware_version': st.column_config.TextColumn('Firmware', width='small'),
        'vulnerabilities_count': st.column_config.NumberColumn('CVEs', width='small'),
        'known_cve_count': st.column_config.NumberColumn('CVEs', width='small'),
        'risk_score': st.column_config.NumberColumn('Risk Score', width='small', format='%.1f'),
        'status': st.column_config.TextColumn('Status', width='small'),
        'country': st.column_config.TextColumn('Country', width='small'),
        'city': st.column_config.TextColumn('City', width='small'),
        'severity': st.column_config.TextColumn('Severity', width='small')
    }
    
    # Data table with selection
    selected_rows = st.dataframe(
        filtered_df[display_cols],
        use_container_width=True,
        height=500,
        column_config=column_config,
        hide_index=True
    )
    
    # Bulk actions
    st.markdown("### 🎯 Bulk Actions")
    col1, col2, col3 = st.columns([2, 2, 6])
    
    with col1:
        if st.button("📊 Generate Report", use_container_width=True):
            try:
                response = requests.get(f"{BACKEND_URL}/export/pdf-report", timeout=60)
                if response.status_code == 200:
                    st.download_button(
                        label="💾 Download PDF",
                        data=response.content,
                        file_name=f"CCTV_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                        mime="application/pdf"
                    )
                else:
                    st.error("Failed to generate report")
            except Exception as e:
                st.error(f"Error: {str(e)}")
    
    with col2:
        if st.button("📥 Export CSV", use_container_width=True):
            csv = filtered_df.to_csv(index=False)
            st.download_button(
                label="💾 Download CSV",
                data=csv,
                file_name=f"devices_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )

else:
    # Empty state with instructions
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; padding: 60px 20px; background: #1e293b; border-radius: 15px; border: 2px dashed #475569;'>
        <h2 style='color: #94a3b8; margin-bottom: 20px;'>📊 Dashboard Empty</h2>
        <p style='font-size: 1.1em; color: #cbd5e1; margin-bottom: 30px;'>
            No data available to display. Get started by:
        </p>
        <div style='display: flex; justify-content: center; gap: 40px; margin-top: 30px;'>
            <div style='text-align: center;'>
                <div style='font-size: 3em; margin-bottom: 10px;'>📤</div>
                <h3 style='color: #667eea;'>Upload Dataset</h3>
                <p style='color: #94a3b8;'>Upload a CSV/JSON file<br/>with device data</p>
            </div>
            <div style='text-align: center;'>
                <div style='font-size: 3em; margin-bottom: 10px;'>🔍</div>
                <h3 style='color: #667eea;'>Scan Network</h3>
                <p style='color: #94a3b8;'>Enter an IP address<br/>or range to scan</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
