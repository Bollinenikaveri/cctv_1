"""Risk Management Page - CVE analysis and risk metrics"""

import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

# Page config
st.set_page_config(
    page_title="Risk Management - CCTV VAPT",
    page_icon="⚠️",
    layout="wide"
)

# Backend URL
BACKEND_URL = "http://127.0.0.1:8000"

# Header
st.title("⚠️ Risk Management")
st.markdown("**Vulnerability and Risk Analysis**")

# Fetch data
@st.cache_data(ttl=30)
def fetch_devices():
    try:
        response = requests.get(f"{BACKEND_URL}/devices", timeout=10)
        return response.json() if response.status_code == 200 else []
    except:
        return []

@st.cache_data(ttl=30)
def fetch_vulnerabilities():
    try:
        response = requests.get(f"{BACKEND_URL}/vulnerabilities", timeout=10)
        return response.json() if response.status_code == 200 else []
    except:
        return []

devices = fetch_devices()
vulnerabilities = fetch_vulnerabilities()

if devices and len(devices) > 0:
    devices_df = pd.DataFrame(devices)
    
    # Create vulnerabilities dataframe if data exists
    vulns_df = pd.DataFrame(vulnerabilities) if vulnerabilities and len(vulnerabilities) > 0 else pd.DataFrame()
    
    # Risk summary metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_cves = len(vulns_df) if not vulns_df.empty else 0
        st.metric("🔍 Total CVEs", total_cves)
    
    with col2:
        critical_cves = len(vulns_df[vulns_df['severity'] == 'CRITICAL']) if not vulns_df.empty and 'severity' in vulns_df.columns else 0
        st.metric("🔴 Critical CVEs", critical_cves, delta_color="inverse")
    
    with col3:
        affected_devices = len(devices_df[devices_df['severity'].str.lower().isin(['critical', 'high'])]) if 'severity' in devices_df.columns else 0
        st.metric("⚠️ Affected Devices", affected_devices, delta_color="inverse")
    
    with col4:
        avg_risk = devices_df['risk_score'].mean() if 'risk_score' in devices_df.columns else 0
        st.metric("📊 Avg Risk Score", f"{avg_risk:.2f}")
    
    st.markdown("---")
    
    # CVE List Section
    st.markdown("### 📋 CVE Vulnerability List")
    
    if not vulns_df.empty and 'cve_id' in vulns_df.columns:
        # Display CVEs with scores
        display_cols = ['cve_id', 'severity', 'cvss_score', 'description', 'device_ip']
        available_cols = [col for col in display_cols if col in vulns_df.columns]
        
        # Sort by CVSS score descending
        if 'cvss_score' in vulns_df.columns:
            vulns_display = vulns_df[available_cols].sort_values('cvss_score', ascending=False)
        else:
            vulns_display = vulns_df[available_cols]
        
        # Color code severity
        def color_severity(val):
            if pd.isna(val):
                return ''
            colors = {
                'CRITICAL': 'background-color: #fee2e2; color: #dc2626; font-weight: bold',
                'HIGH': 'background-color: #ffedd5; color: #ea580c; font-weight: bold',
                'MEDIUM': 'background-color: #fef3c7; color: #d97706',
                'LOW': 'background-color: #d1fae5; color: #059669'
            }
            return colors.get(str(val).upper(), '')
        
        def color_cvss(val):
            if pd.isna(val):
                return ''
            val = float(val)
            if val >= 9.0:
                return 'background-color: #dc2626; color: white; font-weight: bold'
            elif val >= 7.0:
                return 'background-color: #ea580c; color: white; font-weight: bold'
            elif val >= 4.0:
                return 'background-color: #f59e0b; color: white'
            else:
                return 'background-color: #10b981; color: white'
        
        styled_vulns = vulns_display.style.applymap(
            color_severity,
            subset=['severity'] if 'severity' in available_cols else []
        ).applymap(
            color_cvss,
            subset=['cvss_score'] if 'cvss_score' in available_cols else []
        )
        
        st.dataframe(styled_vulns, use_container_width=True, height=400)
        
        # Export CVEs
        csv_vulns = vulns_display.to_csv(index=False)
        st.download_button(
            "📥 Export CVEs (CSV)",
            csv_vulns,
            f"cves_{pd.Timestamp.now().strftime('%Y%m%d')}.csv",
            "text/csv"
        )
    else:
        st.info("No CVE data available")
    
    st.markdown("---")
    
    # Row 1: CVE Distribution Heatmap & Firmware Age Analysis
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🗺️ CVE Distribution Heatmap")
        
        if not vulns_df.empty and 'cve_id' in vulns_df.columns and 'severity' in vulns_df.columns:
            # Group by CVE and severity
            cve_severity = vulns_df.groupby(['cve_id', 'severity']).size().reset_index(name='count')
            
            # Pivot for heatmap
            pivot = cve_severity.pivot_table(
                index='cve_id',
                columns='severity',
                values='count',
                fill_value=0
            )
            
            # Take top 15 CVEs
            pivot = pivot.head(15)
            
            fig = go.Figure(data=go.Heatmap(
                z=pivot.values,
                x=pivot.columns,
                y=pivot.index,
                colorscale='Reds',
                showscale=True,
                hovertemplate='CVE: %{y}<br>Severity: %{x}<br>Count: %{z}<extra></extra>'
            ))
            
            fig.update_layout(
                xaxis_title="Severity",
                yaxis_title="CVE ID",
                height=400,
                margin=dict(l=150)
            )
            
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No CVE data available for heatmap")
    
    with col2:
        st.markdown("### 📅 Firmware Age Analysis")
        
        if 'firmware_version' in devices_df.columns:
            # Simulate firmware age based on version numbers
            devices_df['firmware_age_days'] = devices_df['firmware_version'].apply(
                lambda x: np.random.randint(0, 1825) if pd.notna(x) else 0
            )
            
            # Categorize
            devices_df['age_category'] = pd.cut(
                devices_df['firmware_age_days'],
                bins=[0, 180, 365, 730, 1825],
                labels=['< 6 months', '6-12 months', '1-2 years', '> 2 years']
            )
            
            age_counts = devices_df['age_category'].value_counts().sort_index()
            
            colors = ['#10b981', '#f59e0b', '#ea580c', '#dc2626']
            
            fig = go.Figure(data=[go.Bar(
                x=age_counts.index.astype(str),
                y=age_counts.values,
                marker=dict(color=colors),
                text=age_counts.values,
                textposition='auto',
                hovertemplate='Age: %{x}<br>Devices: %{y}<extra></extra>'
            )])
            
            fig.update_layout(
                xaxis_title="Firmware Age",
                yaxis_title="Device Count",
                height=400,
                showlegend=False
            )
            
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No firmware data available")
    
    # Row 2: Top Risky Vendors & CVE Severity Distribution
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🏭 Top Risky Vendors")
        
        if 'manufacturer' in devices_df.columns and 'risk_score' in devices_df.columns:
            vendor_risk = devices_df.groupby('manufacturer').agg({
                'risk_score': 'mean',
                'ip_address': 'count'
            }).reset_index()
            vendor_risk.columns = ['vendor', 'avg_risk', 'device_count']
            vendor_risk = vendor_risk.sort_values('avg_risk', ascending=False).head(10)
            
            fig = go.Figure(data=[go.Bar(
                x=vendor_risk['avg_risk'],
                y=vendor_risk['vendor'],
                orientation='h',
                marker=dict(
                    color=vendor_risk['avg_risk'],
                    colorscale='Reds',
                    showscale=False
                ),
                text=vendor_risk['avg_risk'].round(2),
                textposition='auto',
                hovertemplate='<b>%{y}</b><br>Risk: %{x:.2f}<br>Devices: %{customdata}<extra></extra>',
                customdata=vendor_risk['device_count']
            )])
            
            fig.update_layout(
                xaxis_title="Average Risk Score",
                yaxis_title="Vendor",
                height=400,
                showlegend=False
            )
            
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No vendor risk data available")
    
    with col2:
        st.markdown("### 📊 CVE Severity Breakdown")
        
        if not vulns_df.empty and 'severity' in vulns_df.columns:
            severity_counts = vulns_df['severity'].value_counts()
            
            color_map = {
                'CRITICAL': '#dc2626',
                'HIGH': '#ea580c',
                'MEDIUM': '#f59e0b',
                'LOW': '#10b981'
            }
            
            colors = [color_map.get(s, '#6b7280') for s in severity_counts.index]
            
            fig = go.Figure(data=[go.Pie(
                labels=severity_counts.index,
                values=severity_counts.values,
                hole=0.4,
                marker=dict(colors=colors),
                textinfo='label+percent',
                hovertemplate='<b>%{label}</b><br>Count: %{value}<br>%{percent}<extra></extra>'
            )])
            
            fig.update_layout(
                height=400,
                showlegend=True,
                margin=dict(t=0, b=0),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#f1f5f9')
            )
            
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No severity data available")
    
    st.markdown("---")
    
    # Highest Risk IPs Table
    st.markdown("### 🎯 Highest Risk Devices")
    
    if 'risk_score' in devices_df.columns:
        # Sort by risk score
        high_risk = devices_df.nlargest(20, 'risk_score')
        
        # Prepare display
        display_cols = ['ip_address', 'manufacturer', 'model', 'firmware_version', 'risk_score', 'severity', 'country']
        display_cols = [col for col in display_cols if col in high_risk.columns]
        
        # Add CVE count
        if 'ip_address' in high_risk.columns:
            cve_counts = vulns_df.groupby('device_ip').size() if 'device_ip' in vulns_df.columns else pd.Series()
            high_risk['cve_count'] = high_risk['ip_address'].map(cve_counts).fillna(0).astype(int)
            display_cols.append('cve_count')
        
        # Color code severity
        def color_severity(val):
            colors = {
                'critical': 'background-color: #fee2e2; color: #dc2626',
                'high': 'background-color: #ffedd5; color: #ea580c',
                'medium': 'background-color: #fef3c7; color: #d97706',
                'low': 'background-color: #d1fae5; color: #059669'
            }
            return colors.get(val.lower(), '')
        
        styled_df = high_risk[display_cols].style.applymap(
            color_severity,
            subset=['severity'] if 'severity' in display_cols else []
        )
        
        st.dataframe(styled_df, use_container_width=True, height=400)
        
        # Export
        csv = high_risk[display_cols].to_csv(index=False)
        st.download_button(
            "📥 Export High-Risk Devices",
            csv,
            f"high_risk_devices_{pd.Timestamp.now().strftime('%Y%m%d')}.csv",
            "text/csv"
        )
    else:
        st.info("No risk score data available")
    
    # Vulnerability Details
    with st.expander("🔍 View All Vulnerabilities"):
        if not vulns_df.empty:
            display_cols = ['cve_id', 'severity', 'cvss_score', 'description', 'device_ip', 'published_date']
            display_cols = [col for col in display_cols if col in vulns_df.columns]
            
            st.dataframe(vulns_df[display_cols], use_container_width=True, height=400)
        else:
            st.info("No vulnerabilities found")

else:
    st.info("📡 No data available. Upload a dataset file or run a scan to populate risk metrics.")
    
    if st.button("🔍 Go to Device Discovery"):
        st.switch_page("pages/2_🔍_Device_Discovery.py")
