"""Scheduled Scans Page - Manage past and future scans"""

import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import time

# Page config
st.set_page_config(
    page_title="Scheduled Scans - CCTV VAPT",
    page_icon="⏰",
    layout="wide"
)

# Backend URL
BACKEND_URL = "http://127.0.0.1:8000"

# Header
st.title("⏰ Scheduled Scans")
st.markdown("**Manage Network Scanning Schedule**")

# Tabs for different views
tab1, tab2, tab3 = st.tabs(["📅 Scan History", "🔮 Upcoming Scans", "➕ Create Schedule"])

with tab1:
    st.markdown("### 📊 Scan Timeline & Results")
    
    # Fetch scan history
    @st.cache_data(ttl=30)
    def fetch_scan_history():
        try:
            response = requests.get(f"{BACKEND_URL}/scans/history", timeout=10)
            return response.json() if response.status_code == 200 else []
        except:
            return []
    
    scans = fetch_scan_history()
    
    if scans:
        df = pd.DataFrame(scans)
        
        # Summary metrics
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Scans", len(df))
        with col2:
            completed = len(df[df['status'] == 'completed']) if 'status' in df.columns else 0
            st.metric("Completed", completed)
        with col3:
            failed = len(df[df['status'] == 'failed']) if 'status' in df.columns else 0
            st.metric("Failed", failed, delta_color="inverse")
        with col4:
            total_devices = df['devices_found'].sum() if 'devices_found' in df.columns else 0
            st.metric("Devices Found", int(total_devices))
        
        st.markdown("---")
        
        # Timeline chart
        if 'timestamp' in df.columns:
            df['date'] = pd.to_datetime(df['timestamp']).dt.date
            daily_scans = df.groupby('date').agg({
                'devices_found': 'sum',
                'scan_id': 'count'
            }).reset_index()
            daily_scans.columns = ['date', 'devices_found', 'scan_count']
            
            fig = go.Figure()
            
            fig.add_trace(go.Scatter(
                x=daily_scans['date'],
                y=daily_scans['devices_found'],
                mode='lines+markers',
                name='Devices Found',
                line=dict(color='#667eea', width=3),
                marker=dict(size=10),
                fill='tozeroy',
                yaxis='y1'
            ))
            
            fig.add_trace(go.Bar(
                x=daily_scans['date'],
                y=daily_scans['scan_count'],
                name='Scan Count',
                marker=dict(color='#10b981'),
                yaxis='y2',
                opacity=0.6
            ))
            
            fig.update_layout(
                title="Scan Activity Over Time",
                xaxis_title="Date",
                yaxis=dict(title="Devices Found", side='left'),
                yaxis2=dict(title="Scan Count", side='right', overlaying='y'),
                height=400,
                hovermode='x unified'
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        
        # Scan results table
        st.markdown("### 📋 Scan History Details")
        
        display_cols = ['timestamp', 'scan_type', 'target', 'devices_found', 'vulnerabilities_found', 'status', 'duration']
        display_cols = [col for col in display_cols if col in df.columns]
        
        if 'timestamp' in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp']).dt.strftime('%Y-%m-%d %H:%M:%S')
        
        st.dataframe(df[display_cols], use_container_width=True, height=400)
        
        # Scan statistics by type
        col1, col2 = st.columns(2)
        
        with col1:
            if 'scan_type' in df.columns:
                st.markdown("#### Scans by Type")
                scan_type_counts = df['scan_type'].value_counts()
                
                fig = px.pie(
                    values=scan_type_counts.values,
                    names=scan_type_counts.index,
                    title="Scan Distribution",
                    hole=0.4
                )
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            if 'status' in df.columns:
                st.markdown("#### Status Distribution")
                status_counts = df['status'].value_counts()
                
                color_map = {'completed': '#10b981', 'failed': '#dc2626', 'running': '#f59e0b'}
                colors = [color_map.get(status, '#6b7280') for status in status_counts.index]
                
                fig = go.Figure(data=[go.Bar(
                    x=status_counts.index,
                    y=status_counts.values,
                    marker=dict(color=colors),
                    text=status_counts.values,
                    textposition='auto'
                )])
                
                fig.update_layout(
                    title="Scan Status",
                    xaxis_title="Status",
                    yaxis_title="Count",
                    showlegend=False
                )
                
                st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("📡 No scan history available yet.")

with tab2:
    st.markdown("### 🔮 Upcoming Scheduled Scans")
    
    # Fetch scheduled scans
    @st.cache_data(ttl=5)  # Reduced cache time for faster updates
    def fetch_scheduled_scans():
        try:
            response = requests.get(f"{BACKEND_URL}/scans/scheduled", timeout=10)
            return response.json() if response.status_code == 200 else []
        except:
            return []
    
    scheduled = fetch_scheduled_scans()
    
    if scheduled:
        st.success(f"📅 {len(scheduled)} scheduled scan(s) found")
        df = pd.DataFrame(scheduled)
        
        # Sort by next run time
        if 'next_run' in df.columns:
            df['next_run'] = pd.to_datetime(df['next_run'])
            df = df.sort_values('next_run')
        
        # Display upcoming scans
        for idx, scan in df.iterrows():
            with st.expander(f"📅 {scan.get('name', 'Unnamed Scan')} - Next: {scan.get('next_run', 'N/A')}"):
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.write(f"**Type:** {scan.get('scan_type', 'N/A')}")
                    st.write(f"**Target:** {scan.get('target', 'N/A')}")
                    st.write(f"**Frequency:** {scan.get('frequency', 'N/A')}")
                    st.write(f"**Status:** {scan.get('status', 'N/A')}")
                
                with col2:
                    if st.button(f"▶️ Run Now", key=f"run_{scan.get('schedule_id')}"):
                        st.info("Running scan...")
                    
                    if st.button(f"❌ Delete", key=f"delete_{scan.get('schedule_id')}"):
                        try:
                            response = requests.delete(f"{BACKEND_URL}/scans/scheduled/{scan.get('schedule_id')}")
                            if response.status_code == 200:
                                st.success("Deleted!")
                                st.cache_data.clear()
                                time.sleep(0.5)
                                st.rerun()
                        except Exception as e:
                            st.error(f"Error: {e}")
    else:
        st.info("📅 No scheduled scans. Create one in the next tab.")

with tab3:
    st.markdown("### ➕ Create New Scan Schedule")
    
    col1, col2 = st.columns(2)
    
    with col1:
        schedule_name = st.text_input("Schedule Name", placeholder="Daily Network Scan")
        
        scan_type = st.selectbox(
            "Scan Type",
            ["Network Range", "Vendor Search", "Global Search", "Full Network"]
        )
        
        if scan_type == "Network Range":
            target = st.text_input("IP Range", "192.168.1.0/24")
        elif scan_type == "Vendor Search":
            target = st.selectbox("Vendor", ["Hikvision", "Dahua", "Axis", "Uniview"])
        else:
            target = st.text_input("Target", placeholder="e.g., US, port:554")
        
        frequency = st.selectbox(
            "Frequency",
            ["Hourly", "Daily", "Weekly", "Monthly"]
        )
    
    with col2:
        start_time = st.time_input("Start Time", value=datetime.now().time())
        
        enable_cve = st.checkbox("Enable CVE Lookup", value=True)
        enable_notifications = st.checkbox("Enable Notifications", value=False)
        
        if enable_notifications:
            notification_email = st.text_input("Email", placeholder="admin@example.com")
        
        max_duration = st.slider("Max Duration (minutes)", 5, 120, 30)
    
    if st.button("💾 Create Schedule", type="primary", use_container_width=True):
        if not schedule_name or not target:
            st.error("Please fill in all required fields")
        else:
            try:
                payload = {
                    "name": schedule_name,
                    "scan_type": scan_type,
                    "target": target,
                    "frequency": frequency,
                    "start_time": start_time.strftime("%H:%M"),
                    "enable_cve": enable_cve,
                    "enable_notifications": enable_notifications,
                    "notification_email": notification_email if enable_notifications else None,
                    "max_duration": max_duration
                }
                
                response = requests.post(f"{BACKEND_URL}/scans/schedule", json=payload, timeout=10)
                
                if response.status_code == 200:
                    result = response.json()
                    st.success(f"✅ Schedule created successfully! Next run: {result.get('next_run', 'N/A')}")
                    # Clear cache to show new schedule immediately
                    st.cache_data.clear()
                    time.sleep(1)
                    st.rerun()
                else:
                    st.error(f"❌ Failed to create schedule: {response.text}")
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
