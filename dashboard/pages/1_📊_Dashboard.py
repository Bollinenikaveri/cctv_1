"""Dashboard Page - High-level Statistics and Visualizations"""

import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# Page config
st.set_page_config(
    page_title="Dashboard - CCTV VAPT",
    page_icon="📊",
    layout="wide"
)

# Backend URL
BACKEND_URL = "http://127.0.0.1:8000"

# Custom CSS
st.markdown("""
<style>
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    .chart-container {
        background: #1e293b;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.3);
    }
</style>
""", unsafe_allow_html=True)

# Header
st.title("📊 Dashboard Overview")
st.markdown("**Real-time CCTV Security Posture**")

# Fetch data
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

overview = fetch_overview()
devices = fetch_devices()

# High-level metrics
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "🎥 Total Devices",
        overview.get('total_devices', 0),
        delta=None,
        help="Total CCTV devices discovered"
    )

with col2:
    online = overview.get('online_devices', 0)
    total = overview.get('total_devices', 1)
    st.metric(
        "🟢 Online Devices",
        online,
        delta=f"{(online/total*100):.1f}%" if total > 0 else "0%",
        help="Currently online devices"
    )

with col3:
    vulnerable = overview.get('vulnerable_devices', 0)
    st.metric(
        "⚠️ Vulnerable Devices",
        vulnerable,
        delta=f"{(vulnerable/total*100):.1f}%" if total > 0 else "0%",
        delta_color="inverse",
        help="Devices with known vulnerabilities"
    )

with col4:
    critical = overview.get('critical_severity_count', 0)
    st.metric(
        "🔴 Critical Issues",
        critical,
        delta_color="inverse",
        help="Critical severity vulnerabilities"
    )

st.markdown("---")

# Charts section
if devices:
    df = pd.DataFrame(devices)
    
    # Row 1: Severity Distribution & Port Distribution
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🎯 Severity Distribution")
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
                margin=dict(t=0, b=0, l=0, r=0)
            )
            
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No severity data available")
    
    with col2:
        st.markdown("### 🔌 Port Distribution")
        
        # Extract ports from devices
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
                    margin=dict(t=20, b=0)
                )
                
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No port data available")
        else:
            st.info("No port data available")
    
    # Row 2: Device Vendors & Geo Distribution
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🏭 Device Vendors")
        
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
                margin=dict(t=0, b=0, l=0, r=0)
            )
            
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No vendor data available")
    
    with col2:
        st.markdown("### 🌍 Geographic Distribution")
        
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
                margin=dict(t=20, b=0)
            )
            
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No geographic data available")
    
    # Row 3: Vulnerability Trend Over Time
    st.markdown("### 📈 Vulnerability Trend Over Time")
    
    # Fetch predictions for trend analysis
    try:
        pred_response = requests.get(f"{BACKEND_URL}/ml/predictions", timeout=10)
        if pred_response.status_code == 200:
            predictions = pred_response.json()
            
            if predictions:
                pred_df = pd.DataFrame(predictions)
                
                if 'timestamp' in pred_df.columns:
                    pred_df['date'] = pd.to_datetime(pred_df['timestamp']).dt.date
                    daily_vulns = pred_df.groupby('date').size().reset_index(name='count')
                    
                    fig = go.Figure()
                    
                    fig.add_trace(go.Scatter(
                        x=daily_vulns['date'],
                        y=daily_vulns['count'],
                        mode='lines+markers',
                        name='Vulnerabilities',
                        line=dict(color='#dc2626', width=3),
                        marker=dict(size=8),
                        fill='tozeroy',
                        fillcolor='rgba(220, 38, 38, 0.1)',
                        hovertemplate='<b>Date: %{x}</b><br>Count: %{y}<extra></extra>'
                    ))
                    
                    fig.update_layout(
                        xaxis_title="Date",
                        yaxis_title="Vulnerability Count",
                        height=300,
                        showlegend=False,
                        margin=dict(t=20, b=0)
                    )
                    
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("No timestamp data available for trend analysis")
            else:
                st.info("No prediction data available")
        else:
            st.info("No vulnerability trend data available")
    except Exception as e:
        st.info("Unable to fetch vulnerability trends")

else:
    st.info("📡 No devices discovered yet. Start a scan to populate the dashboard.")
    
    if st.button("🔍 Run Network Scan"):
        st.switch_page("pages/2_🔍_Device_Discovery.py")
