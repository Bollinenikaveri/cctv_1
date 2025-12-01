"""Global Radar Page - Full-screen map view with device markers"""

import streamlit as st
import requests
import folium
from streamlit_folium import st_folium
import pandas as pd

# Page config
st.set_page_config(
    page_title="Global Radar - CCTV VAPT",
    page_icon="🌍",
    layout="wide"
)

# Backend URL
BACKEND_URL = "http://127.0.0.1:8000"

# Initialize session state for search results
if 'global_search_results' not in st.session_state:
    st.session_state.global_search_results = None
if 'global_search_params' not in st.session_state:
    st.session_state.global_search_params = None

# Header
st.title("🌍 Global CCTV Radar")
st.markdown("**Worldwide CCTV Device Discovery**")

# Test Shodan API Connection
with st.expander("🔧 API Diagnostics"):
    if st.button("Test Shodan API Connection"):
        try:
            response = requests.get(f"{BACKEND_URL}/map/api-info", timeout=10)
            if response.status_code == 200:
                api_info = response.json().get('api_info', {})
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Query Credits", api_info.get('query_credits', 'N/A'))
                with col2:
                    st.metric("Scan Credits", api_info.get('scan_credits', 'N/A'))
                with col3:
                    st.metric("Plan", api_info.get('plan', 'N/A'))
                st.success("✅ API connection successful!")
            else:
                st.error("❌ Failed to connect to API")
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")
    
    st.markdown("**Test Simple Query:**")
    test_col1, test_col2 = st.columns(2)
    with test_col1:
        test_country = st.text_input("Test Country", "IN", key="test_country")
    with test_col2:
        test_vendor = st.selectbox("Test Vendor", [None, "Hikvision", "Dahua"], key="test_vendor")
    
    if st.button("Run Test Query"):
        try:
            params = {"country": test_country}
            if test_vendor:
                params["vendor"] = test_vendor
            response = requests.get(f"{BACKEND_URL}/map/test-query", params=params, timeout=30)
            if response.status_code == 200:
                result = response.json()
                st.write(f"**Query:** `{result.get('query')}`")
                st.write(f"**Total Available:** {result.get('total_available', 0)}")
                st.write(f"**First Page Results:** {result.get('first_page_results', 0)}")
                if result.get('total_available', 0) > 0:
                    st.success(result.get('message', 'Success'))
                else:
                    st.warning(result.get('message', 'No results'))
                    if result.get('suggestions'):
                        st.write("**Suggestions:**")
                        for sug in result['suggestions']:
                            st.write(f"- {sug}")
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")

st.markdown("---")

# Search controls
col1, col2, col3, col4, col5 = st.columns([2, 2, 2, 1, 1])

with col1:
    location_input = st.text_input(
        "📍 Location",
        placeholder="e.g., US, India, New York",
        key="location"
    )

with col2:
    vendor_input = st.selectbox(
        "🏭 Vendor",
        ["All", "Hikvision", "Dahua", "Axis", "Uniview", "Foscam"],
        key="vendor"
    )

with col3:
    model_input = st.text_input(
        "📹 Model",
        placeholder="e.g., DS-2CD",
        key="model"
    )

with col4:
    port_filter = st.selectbox(
        "🔌 Port",
        [None, 554, 37777, 8000, 8080, 80, 443],
        format_func=lambda x: "All" if x is None else str(x),
        key="port"
    )

with col5:
    severity_filter = st.selectbox(
        "⚠️ Severity",
        [None, "critical", "high", "medium", "low"],
        format_func=lambda x: "All" if x is None else x.title(),
        key="severity"
    )

# Search button
col1, col2 = st.columns([1, 5])
with col1:
    max_results = st.slider("Max Results", 10, 200, 50, key="max_results")
with col2:
    search_button = st.button("🔍 Search Global Map", type="primary", use_container_width=True)

if search_button:
    if not location_input and vendor_input == "All" and not model_input:
        st.warning("⚠️ Please enter at least one search parameter (location, vendor, or model)")
    else:
        with st.spinner("🔍 Searching global CCTV devices via Shodan API..."):
            try:
                payload = {
                    "location": location_input.strip() if location_input and location_input.strip() else None,
                    "model": model_input.strip() if model_input and model_input.strip() else None,
                    "vendor": vendor_input if vendor_input != "All" else None,
                    "port": port_filter,
                    "severity": severity_filter,
                    "max_results": max_results
                }
                
                response = requests.post(f"{BACKEND_URL}/map/search", json=payload, timeout=120)
                
                if response.status_code == 200:
                    result = response.json()
                    
                    if result.get("status") == "success":
                        # Store results in session state
                        st.session_state.global_search_results = result
                        st.session_state.global_search_params = payload
                        st.rerun()
                    else:
                        st.error(f"❌ Search failed: {result.get('message', 'Unknown error')}")
                else:
                    error_text = response.text
                    st.error(f"❌ Server error: {response.status_code}")
                    with st.expander("Show error details"):
                        st.code(error_text)
            except requests.exceptions.Timeout:
                st.error("❌ Request timeout - Search took too long. Try reducing max results or narrowing search.")
            except requests.exceptions.ConnectionError:
                st.error("❌ Connection error - Make sure backend server is running on port 8000")
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
                with st.expander("Show error details"):
                    import traceback
                    st.code(traceback.format_exc())

# Display results from session state
if st.session_state.global_search_results:
    result = st.session_state.global_search_results
    map_data = result.get("map_data", {})
    markers = map_data.get("markers", [])
    summary = map_data.get("summary", {})
    
    # Show clear button
    if st.button("🗑️ Clear Results"):
        st.session_state.global_search_results = None
        st.session_state.global_search_params = None
        st.rerun()
    
    # Check if using demo data
    if markers and summary.get("total_devices", 0) > 0:
        # Show info if this might be demo data
        if summary.get("total_devices", 0) <= 50:
            st.info("ℹ️ **Note:** If Shodan API returns no results (free tier limitations), demo data is shown for visualization. Upgrade to Shodan paid plan for real-time global scanning.")
    
    # Display summary
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Devices", summary.get("total_devices", 0))
    with col2:
        st.metric("🔴 Critical", summary.get("critical_count", 0))
    with col3:
        st.metric("🟠 High", summary.get("high_count", 0))
    with col4:
        st.metric("With Coordinates", summary.get("devices_with_coordinates", 0))
    
    if markers:
        st.markdown("---")
        st.markdown("### 🗺️ Global Device Map")
        
        # Calculate map center
        try:
            lats = [m['coordinates'][0] for m in markers]
            lons = [m['coordinates'][1] for m in markers]
            center_lat = sum(lats) / len(lats)
            center_lon = sum(lons) / len(lons)
            
            # Determine zoom
            lat_range = max(lats) - min(lats)
            lon_range = max(lons) - min(lons)
            max_range = max(lat_range, lon_range)
            
            if max_range < 1:
                zoom = 12
            elif max_range < 5:
                zoom = 8
            elif max_range < 20:
                zoom = 5
            else:
                zoom = 3
            
            # Create map
            m = folium.Map(
                location=[center_lat, center_lon],
                zoom_start=zoom,
                tiles="OpenStreetMap"
            )
            
            # Add markers
            for marker in markers:
                coords = marker['coordinates']
                severity = marker.get('severity', 'unknown')
                
                # Color by severity - use valid folium colors
                color_map = {
                    'critical': 'red',
                    'high': 'orange',
                    'medium': 'lightgreen',
                    'low': 'green',
                    'unknown': 'blue'
                }
                color = color_map.get(severity, 'blue')
                
                # Format ports
                ports = marker.get('open_ports', [])
                ports_str = ', '.join(map(str, ports[:5]))
                if len(ports) > 5:
                    ports_str += '...'
                
                # Create popup
                popup_html = f"""
                <div style='font-family: Arial; width: 300px;'>
                    <h4 style='color: #667eea; margin: 0;'>📹 {marker.get('product', 'Unknown')}</h4>
                    <p style='margin: 5px 0; font-size: 12px;'><b>IP:</b> {marker.get('ip_address', 'N/A')}</p>
                    <p style='margin: 5px 0; font-size: 12px;'><b>Location:</b> {marker.get('city', 'Unknown')}, {marker.get('country', 'Unknown')}</p>
                    <p style='margin: 5px 0; font-size: 12px;'><b>Firmware:</b> {marker.get('version', 'Unknown')}</p>
                    <p style='margin: 5px 0; font-size: 12px;'><b>Open Ports:</b> {ports_str}</p>
                    <p style='margin: 5px 0; font-size: 12px;'><b>Severity:</b> <span style='color: {color}; font-weight: bold;'>{severity.upper()}</span></p>
                    <p style='margin: 5px 0; font-size: 12px;'><b>Risk Score:</b> {marker.get('risk_score', 0):.2f}</p>
                    <p style='margin: 5px 0; font-size: 12px;'><b>CVEs:</b> {marker.get('cve_count', 0)}</p>
                </div>
                """
                
                folium.Marker(
                    location=coords,
                    popup=folium.Popup(popup_html, max_width=300),
                    icon=folium.Icon(color=color, icon='video-camera', prefix='fa'),
                    tooltip=f"{marker.get('ip_address')} - {marker.get('product')}"
                ).add_to(m)
            
            # Display map
            st_folium(m, width=None, height=600, key="global_map")
            
        except Exception as e:
            st.error(f"Error rendering map: {str(e)}")
            import traceback
            st.code(traceback.format_exc())
        
        # Device details table
        st.markdown("---")
        st.markdown("### 📋 Discovered Devices")
        
        devices_df = pd.DataFrame([
            {
                "IP": m['ip_address'],
                "Model": m['product'],
                "Firmware": m.get('version', 'Unknown'),
                "Location": f"{m['city']}, {m['country']}",
                "Ports": ', '.join(map(str, m['open_ports'][:5])),
                "Severity": m['severity'].upper(),
                "Risk": f"{m['risk_score']:.2f}",
                "CVEs": m['cve_count']
            }
            for m in markers
        ])
        
        st.dataframe(devices_df, width='stretch', height=300)
        
        # Download CSV
        csv = devices_df.to_csv(index=False)
        st.download_button(
            "📥 Download Results (CSV)",
            csv,
            f"global_map_{st.session_state.global_search_params.get('location') or 'all'}_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.csv",
            "text/csv"
        )
    else:
        st.warning("⚠️ No devices with GPS coordinates found. Try different search parameters.")
else:
    # Show example searches
    st.info("💡 **Tips:** Enter a location (country/city) or select a vendor to discover devices worldwide")
    
    with st.expander("📖 Example Searches"):
        st.markdown("""
        **By Location:**
        - `United States` or `US`
        - `China` or `CN`
        - `India` or `IN`
        - `Japan` or `JP`
        
        **By Vendor:**
        - Select `Hikvision` (most common)
        - Select `Dahua`
        - Select `Axis`
        
        **Combined:**
        - Location: `US`, Vendor: `Hikvision`
        - Location: `CN`, Model: `DS-2CD`
        """)
