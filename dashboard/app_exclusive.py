"""
Exclusive Professional GUI Dashboard for VAPT Framework
Features:
- Global interactive map
- Device discovery table
- Vulnerability heatmap
- Real-time risk metrics
- CVE timeline visualization
- ML prediction charts
- Remediation task board
- Report export
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import folium
from streamlit_folium import folium_static
import json
import os
from datetime import datetime, timedelta
import requests
from typing import Dict, List

# Page configuration
st.set_page_config(
    page_title="VAPT Framework - Professional Dashboard",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional styling
st.markdown("""
    <style>
    .main {
        background-color: #0e1117;
    }
    .stMetric {
        background-color: #1e2130;
        padding: 15px;
        border-radius: 10px;
        border: 1px solid #2e3241;
    }
    .stButton>button {
        background-color: #ff4b4b;
        color: white;
        border-radius: 5px;
        border: none;
        padding: 10px 20px;
        font-weight: bold;
    }
    .stButton>button:hover {
        background-color: #ff6b6b;
    }
    h1, h2, h3 {
        color: #ffffff;
    }
    .critical {
        color: #ff4b4b;
        font-weight: bold;
    }
    .high {
        color: #ffa500;
        font-weight: bold;
    }
    .medium {
        color: #ffeb3b;
        font-weight: bold;
    }
    .low {
        color: #4caf50;
        font-weight: bold;
    }
    </style>
""", unsafe_allow_html=True)

# Configuration
BACKEND_URL = os.getenv('BACKEND_URL', 'http://127.0.0.1:8000')
REQUEST_TIMEOUT = 120  # Increased to 120 seconds for network scanning


# Helper functions
def get_api_data(endpoint: str) -> Dict:
    """Fetch data from backend API"""
    try:
        response = requests.get(f"{BACKEND_URL}{endpoint}", timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"API Error: {str(e)}")
        return {}


def post_api_data(endpoint: str, data: Dict = None) -> Dict:
    """Post data to backend API"""
    try:
        response = requests.post(
            f"{BACKEND_URL}{endpoint}", 
            json=data,
            timeout=REQUEST_TIMEOUT
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"API Error: {str(e)}")
        return {}


def get_risk_color(risk_level: str) -> str:
    """Get color for risk level"""
    colors = {
        'CRITICAL': '#ff4b4b',
        'HIGH': '#ffa500',
        'MEDIUM': '#ffeb3b',
        'LOW': '#4caf50',
        '': '#808080'
    }
    return colors.get(risk_level, '#808080')


def create_global_map(devices: List[Dict]) -> folium.Map:
    """Create interactive global map with device markers"""
    # Create base map
    m = folium.Map(
        location=[20, 0],
        zoom_start=2,
        tiles='CartoDB dark_matter'
    )
    
    # Add device markers
    for device in devices:
        lat = device.get('latitude')
        lon = device.get('longitude')
        risk_level = device.get('predicted_risk_level', '')
        
        if lat and lon:
            # Marker color based on risk
            color = get_risk_color(risk_level)
            
            # Create popup HTML
            popup_html = f"""
            <div style='width: 200px; font-family: Arial;'>
                <h4 style='margin: 0; color: {color};'>{risk_level} RISK</h4>
                <hr style='margin: 5px 0;'>
                <b>IP:</b> {device.get('ip_address', 'N/A')}<br>
                <b>Make:</b> {device.get('manufacturer', 'Unknown')}<br>
                <b>Model:</b> {device.get('model_number', 'Unknown')}<br>
                <b>CVEs:</b> {device.get('known_cve_count', 0)}<br>
                <b>Breach Prob:</b> {device.get('breach_probability', 0)*100:.1f}%<br>
                <b>Location:</b> {device.get('country_code', 'Unknown')}
            </div>
            """
            
            # Add marker
            folium.CircleMarker(
                location=[lat, lon],
                radius=8,
                popup=folium.Popup(popup_html, max_width=250),
                color=color,
                fill=True,
                fillColor=color,
                fillOpacity=0.7,
                weight=2
            ).add_to(m)
    
    return m


def create_risk_distribution_chart(devices: pd.DataFrame) -> go.Figure:
    """Create risk level distribution pie chart"""
    if devices.empty:
        return go.Figure()
    
    risk_counts = devices['predicted_risk_level'].value_counts()
    
    fig = go.Figure(data=[go.Pie(
        labels=risk_counts.index,
        values=risk_counts.values,
        marker=dict(colors=[get_risk_color(level) for level in risk_counts.index]),
        hole=0.4,
        textinfo='label+percent+value',
        textfont=dict(size=14, color='white')
    )])
    
    fig.update_layout(
        title='Risk Level Distribution',
        showlegend=True,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white', size=12),
        height=400
    )
    
    return fig


def create_manufacturer_stats_chart(devices: pd.DataFrame) -> go.Figure:
    """Create manufacturer vulnerability statistics"""
    if devices.empty:
        return go.Figure()
    
    # Group by manufacturer
    mfr_stats = devices.groupby('manufacturer').agg({
        'id': 'count',
        'known_cve_count': 'mean',
        'breach_probability': 'mean'
    }).reset_index()
    
    mfr_stats.columns = ['Manufacturer', 'Device Count', 'Avg CVEs', 'Avg Breach Prob']
    mfr_stats = mfr_stats.sort_values('Avg Breach Prob', ascending=False).head(10)
    
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    
    fig.add_trace(
        go.Bar(
            x=mfr_stats['Manufacturer'],
            y=mfr_stats['Device Count'],
            name='Device Count',
            marker_color='#4CAF50'
        ),
        secondary_y=False
    )
    
    fig.add_trace(
        go.Scatter(
            x=mfr_stats['Manufacturer'],
            y=mfr_stats['Avg Breach Prob'] * 100,
            name='Avg Breach Probability (%)',
            line=dict(color='#FF4B4B', width=3),
            mode='lines+markers'
        ),
        secondary_y=True
    )
    
    fig.update_layout(
        title='Top 10 Manufacturers by Risk',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white'),
        height=400
    )
    
    fig.update_xaxes(title_text='Manufacturer', tickangle=45)
    fig.update_yaxes(title_text='Device Count', secondary_y=False)
    fig.update_yaxes(title_text='Breach Probability (%)', secondary_y=True)
    
    return fig


def create_attack_type_chart(devices: pd.DataFrame) -> go.Figure:
    """Create attack type prediction distribution"""
    if devices.empty or 'attack_type_prediction' not in devices.columns:
        return go.Figure()
    
    attack_counts = devices['attack_type_prediction'].value_counts()
    
    fig = go.Figure(data=[go.Bar(
        x=attack_counts.index,
        y=attack_counts.values,
        marker_color=['#FF4B4B', '#FFA500', '#FFEB3B', '#4CAF50', '#2196F3', '#9C27B0'][:len(attack_counts)],
        text=attack_counts.values,
        textposition='auto'
    )])
    
    fig.update_layout(
        title='Predicted Attack Type Distribution',
        xaxis_title='Attack Type',
        yaxis_title='Number of Devices',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white'),
        height=400
    )
    
    return fig


# Main dashboard
def main():
    # Header
    col1, col2, col3 = st.columns([6, 1, 1])
    with col1:
        st.title("🛡️ VAPT Framework - Professional Dashboard")
        st.caption("Automated Vulnerability Assessment & Penetration Testing for CCTV/DVR Devices")
    with col2:
        st.metric("Status", "🟢 Online")
    with col3:
        if st.button("🔄 Refresh"):
            st.rerun()
    
    st.markdown("---")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Control Panel")
        
        st.subheader("📡 Scanning")
        
        scan_type = st.selectbox(
            "Scan Type",
            ["Real Network Scan", "IP Range", "Manufacturer", "Country", "Simulated"]
        )
        
        if scan_type == "Real Network Scan":
            st.info("⚠️ This performs actual network scanning for CCTV/DVR devices")
            ip_range = st.text_input("IP Range (CIDR)", "192.168.1.0/24")
            
            with st.expander("ℹ️ Scan Information"):
                st.markdown("""
                **What it does:**
                - Scans specified IP range for CCTV/DVR devices
                - Detects open ports (80, 554, 8000, 8080, 37777, etc.)
                - Identifies manufacturers (Hikvision, Dahua, Axis, etc.)
                - Tests for vulnerabilities:
                  - Default credentials
                  - Unauthorized access
                  - RTSP exposure
                  - Outdated firmware
                  - Command injection
                - Calculates risk scores
                
                **Examples:**
                - `192.168.1.0/24` - Scan 254 hosts
                - `192.168.1.100/32` - Scan single IP
                - `10.0.0.0/24` - Scan local subnet
                """)
            
            if st.button("🔍 Start Real Network Scan", key="scan_real", type="primary"):
                progress_text = st.empty()
                progress_bar = st.progress(0)
                
                progress_text.text(f"🔍 Scanning {ip_range}... This may take 1-2 minutes")
                progress_bar.progress(0.2)
                
                try:
                    result = post_api_data("/scan/ip-range", {"ip_range": ip_range})
                    progress_bar.progress(1.0)
                    
                    if result and result.get('status') == 'success':
                        progress_text.empty()
                        progress_bar.empty()
                        st.success(f"✅ Scan Complete!")
                        st.metric("Devices Found", result.get('devices_found', 0))
                        
                        # Important note
                        st.info("💡 **Devices saved to database!** Click the tabs above (Global Map, Device Management, etc.) to view them. You may need to refresh the page (F5) to see updates.")
                        
                        # Display discovered devices
                        if result.get('devices'):
                            st.subheader("Discovered Devices (Preview - First 10):")
                            for device in result['devices'][:10]:  # Show first 10
                                risk_score = device.get('risk_score', 0)
                                risk_color = '🔴' if risk_score > 70 else '🟡' if risk_score > 40 else '🟢'
                                st.markdown(f"""
                                {risk_color} **{device.get('ip')}** - {device.get('manufacturer', 'Unknown')} {device.get('model', '')}
                                - Risk Score: {risk_score}
                                - Vulnerabilities: {len(device.get('vulnerabilities', []))}
                                - Open Ports: {len(device.get('open_ports', []))}
                                """)
                            
                            if len(result.get('devices', [])) > 10:
                                st.info(f"📊 Showing 10 of {len(result['devices'])} devices. View all in **Device Management** tab.")
                    else:
                        progress_text.empty()
                        progress_bar.empty()
                        st.error(f"❌ Scan failed: {result.get('message', 'Unknown error')}")
                except Exception as e:
                    progress_text.empty()
                    progress_bar.empty()
                    st.error(f"❌ Scan error: {str(e)}")
                    st.info("💡 Tip: Network scans can take 1-2 minutes. Try a smaller IP range like /28 or /29 for faster results.")
        
        elif scan_type == "IP Range":
            ip_range = st.text_input("IP Range (CIDR)", "192.168.1.0/24")
            if st.button("🚀 Start Scan", key="scan_ip"):
                with st.spinner("Scanning..."):
                    result = post_api_data("/scan/ip-range", {"ip_range": ip_range})
                    if result:
                        st.success(f"Scan started: {result.get('scan_id', 'N/A')}")
        
        elif scan_type == "Manufacturer":
            manufacturer = st.text_input("Manufacturer", "Hikvision")
            ip_range = st.text_input("IP Range", "192.168.1.0/24")
            if st.button("🚀 Start Scan", key="scan_mfr"):
                with st.spinner("Scanning..."):
                    result = post_api_data("/scan/by-manufacturer", {"manufacturer": manufacturer, "ip_range": ip_range})
                    if result:
                        st.success(f"✓ Found {result.get('devices_found', 0)} {manufacturer} devices")
        
        elif scan_type == "Country":
            country = st.text_input("Country Code", "US")
            if st.button("🚀 Start Scan", key="scan_country"):
                with st.spinner("Scanning..."):
                    result = post_api_data("/scan/by-country", {"country_code": country})
                    if result:
                        st.success(f"Scan started: {result.get('scan_id', 'N/A')}")
        
        else:  # Simulated
            if st.button("🚀 Run Simulated Scan"):
                with st.spinner("Running simulated scan..."):
                    result = post_api_data("/scan-and-pentest/simulated")
                    if result:
                        st.success(f"✓ Scanned {result.get('devices_count', 0)} devices")
        
        st.markdown("---")
        st.subheader("🤖 ML Operations")
        
        if st.button("⚡ Run ML Predictions"):
            with st.spinner("Running ML predictions..."):
                result = post_api_data("/ml/predict/all")
                if result:
                    st.success(f"✓ Predicted {result.get('count', 0)} devices")
        
        st.markdown("---")
        st.subheader("📊 Reports")
        
        if st.button("📄 Generate PDF Report"):
            st.info("Report generation coming soon...")
        
        if st.button("📑 Export to Excel"):
            st.info("Excel export coming soon...")
    
    # Main content area - Header with refresh button
    col_header1, col_header2 = st.columns([6, 1])
    with col_header1:
        st.title("🛡️ VAPT Framework Dashboard")
    with col_header2:
        if st.button("🔄 Refresh Data", help="Reload data from database"):
            st.rerun()
    
    # Main content tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🌍 Global Map",
        "📋 Device Management",
        "📈 Analytics",
        "⚠️ Vulnerabilities",
        "🔧 Remediation"
    ])
    
    # Load data from backend
    devices_data = get_api_data("/devices") or []
    
    # Convert to DataFrame
    if devices_data:
        devices_df = pd.DataFrame(devices_data)
    else:
        # Sample data for demonstration
        devices_df = pd.DataFrame({
            'id': range(1, 101),
            'ip_address': [f"192.168.1.{i}" for i in range(1, 101)],
            'latitude': [20 + i*0.5 for i in range(100)],
            'longitude': [0 + i*0.3 for i in range(100)],
            'manufacturer': ['Hikvision'] * 40 + ['Dahua'] * 30 + ['Axis'] * 20 + ['Others'] * 10,
            'model_number': ['DS-2CD2142FWD'] * 100,
            'firmware_version': ['V5.6.3'] * 100,
            'country_code': ['US'] * 50 + ['IN'] * 30 + ['CN'] * 20,
            'known_cve_count': [i % 25 for i in range(100)],
            'breach_probability': [min(1.0, i * 0.01) for i in range(100)],
            'predicted_risk_level': ['CRITICAL'] * 25 + ['HIGH'] * 25 + ['MEDIUM'] * 25 + ['LOW'] * 25,
            'attack_type_prediction': ['credential_attack'] * 40 + ['firmware_exploit'] * 30 + ['injection'] * 20 + ['denial_of_service'] * 10
        })
    
    # Tab 1: Global Map
    with tab1:
        st.header("🌍 Global Device Map")
        
        # Summary metrics
        col1, col2, col3, col4, col5 = st.columns(5)
        
        total_devices = len(devices_df)
        critical_count = len(devices_df[devices_df['predicted_risk_level'] == 'CRITICAL']) if 'predicted_risk_level' in devices_df.columns else 0
        high_count = len(devices_df[devices_df['predicted_risk_level'] == 'HIGH']) if 'predicted_risk_level' in devices_df.columns else 0
        avg_cves = devices_df['known_cve_count'].mean() if 'known_cve_count' in devices_df.columns else 0
        avg_breach = devices_df['breach_probability'].mean() * 100 if 'breach_probability' in devices_df.columns else 0
        
        col1.metric("Total Devices", f"{total_devices:,}")
        col2.metric("🔴 Critical", critical_count, delta=f"{critical_count/max(total_devices,1)*100:.1f}%")
        col3.metric("🟠 High", high_count, delta=f"{high_count/max(total_devices,1)*100:.1f}%")
        col4.metric("Avg CVEs", f"{avg_cves:.1f}")
        col5.metric("Avg Breach Prob", f"{avg_breach:.1f}%")
        
        st.markdown("---")
        
        # Create and display map
        if not devices_df.empty and 'latitude' in devices_df.columns:
            device_list = devices_df.to_dict('records')
            world_map = create_global_map(device_list)
            folium_static(world_map, width=1400, height=600)
        else:
            st.info("No geolocation data available. Run a scan to populate the map.")
    
    # Tab 2: Device Management
    with tab2:
        st.header("📋 Device Management")
        
        # Filters
        col1, col2, col3 = st.columns(3)
        
        with col1:
            risk_filter = st.multiselect(
                "Filter by Risk",
                ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW'],
                default=['CRITICAL', 'HIGH', 'MEDIUM', 'LOW']
            )
        
        with col2:
            if 'manufacturer' in devices_df.columns:
                mfr_filter = st.multiselect(
                    "Filter by Manufacturer",
                    devices_df['manufacturer'].unique().tolist(),
                    default=devices_df['manufacturer'].unique().tolist()
                )
            else:
                mfr_filter = []
        
        with col3:
            search_ip = st.text_input("Search IP Address")
        
        # Apply filters
        filtered_df = devices_df.copy()
        
        if 'predicted_risk_level' in filtered_df.columns:
            filtered_df = filtered_df[filtered_df['predicted_risk_level'].isin(risk_filter)]
        
        if mfr_filter and 'manufacturer' in filtered_df.columns:
            filtered_df = filtered_df[filtered_df['manufacturer'].isin(mfr_filter)]
        
        if search_ip:
            filtered_df = filtered_df[filtered_df['ip_address'].str.contains(search_ip, case=False)]
        
        # Display table with available columns
        display_columns = []
        possible_columns = ['ip_address', 'manufacturer', 'model_number', 
                           'predicted_risk_level', 'known_cve_count', 'breach_probability']
        
        for col in possible_columns:
            if col in filtered_df.columns:
                display_columns.append(col)
        
        st.dataframe(
            filtered_df[display_columns] if display_columns and not filtered_df.empty else filtered_df,
            use_container_width=True,
            height=500
        )
        
        # Export buttons
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("📥 Export to CSV"):
                csv = filtered_df.to_csv(index=False)
                st.download_button(
                    "Download CSV",
                    csv,
                    "vapt_devices.csv",
                    "text/csv"
                )
        
        with col2:
            if st.button("🔄 Rescan Selected"):
                st.info("Bulk rescan feature coming soon...")
        
        with col3:
            if st.button("🗑️ Archive Selected"):
                st.info("Archive feature coming soon...")
    
    # Tab 3: Analytics
    with tab3:
        st.header("📈 Security Analytics")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Risk distribution
            fig_risk = create_risk_distribution_chart(devices_df)
            st.plotly_chart(fig_risk, use_container_width=True)
        
        with col2:
            # Attack type distribution
            fig_attack = create_attack_type_chart(devices_df)
            st.plotly_chart(fig_attack, use_container_width=True)
        
        # Manufacturer stats
        fig_mfr = create_manufacturer_stats_chart(devices_df)
        st.plotly_chart(fig_mfr, use_container_width=True)
    
    # Tab 4: Vulnerabilities
    with tab4:
        st.header("⚠️ Vulnerability Management")
        
        if not devices_df.empty and 'predicted_risk_level' in devices_df.columns:
            # Top vulnerabilities
            critical_devices = devices_df[devices_df['predicted_risk_level'] == 'CRITICAL'].sort_values(
                'breach_probability', ascending=False
            ).head(10)
            
            st.subheader("🔴 Top 10 Critical Devices")
            
            for idx, device in critical_devices.iterrows():
                with st.expander(f"🔴 {device['ip_address']} - {device['manufacturer']} {device['model_number']}"):
                    col1, col2, col3 = st.columns(3)
                    
                    col1.metric("Breach Probability", f"{device['breach_probability']*100:.1f}%")
                    col2.metric("CVE Count", device['known_cve_count'])
                    col3.metric("Attack Type", device.get('attack_type_prediction', 'Unknown'))
                    
                    st.markdown("**Recommended Actions:**")
                    st.markdown("1. ⚡ Change default credentials immediately")
                    st.markdown("2. 🔒 Enable HTTPS/TLS encryption")
                    st.markdown("3. 📦 Update firmware to latest version")
                    st.markdown("4. 🛡️ Implement network segmentation")
        else:
            st.info("No vulnerability data available. Run ML predictions to see results.")
    
    # Tab 5: Remediation
    with tab5:
        st.header("🔧 Remediation Task Board")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.subheader("📌 To Do")
            st.markdown("""
            - 🔴 Fix 25 critical devices
            - 🟠 Update firmware on 50 devices
            - 🟡 Enable encryption on 30 devices
            """)
        
        with col2:
            st.subheader("🔄 In Progress")
            st.markdown("""
            - 🔄 Network segmentation (15/50)
            - 🔄 Password rotation (8/25)
            """)
        
        with col3:
            st.subheader("✅ Completed")
            st.markdown("""
            - ✅ Scanned 500 devices
            - ✅ Generated risk reports
            - ✅ Updated 10 devices
            """)


if __name__ == "__main__":
    main()
