import streamlit as st
import pandas as pd
import requests
import time
import pydeck as pdk

# --- Configuration ---
st.set_page_config(page_title="Project AETHER: Mission Control", layout="wide")
st.title("🛰️ Project AETHER: Orbital Command")

API_URL = "http://localhost:8000"

# --- 1. Ground Station Data ---
STATIONS = pd.DataFrame([
    {"name": "Bangalore", "lat": 13.0, "lon": 77.5},
    {"name": "Svalbard", "lat": 78.2, "lon": 15.6},
    {"name": "Haridwar", "lat": 29.9, "lon": 78.1}
])

# Initialize View State in session_state to prevent the map from resetting its zoom/position
if 'view_state' not in st.session_state:
    st.session_state.view_state = pdk.ViewState(
        latitude=10,
        longitude=0,
        zoom=1,
        pitch=0,
    )

# --- 2. Sidebar Controls ---
st.sidebar.header("🕹️ Simulation Control")
time_step = st.sidebar.slider("Step Size (seconds)", 60, 3600, 300)

if st.sidebar.button("⏩ Run RK4 Propagator"):
    try:
        requests.post(f"{API_URL}/api/simulate/step", json={"dt": time_step}, timeout=2)
        st.sidebar.success(f"Advanced by {time_step}s")
    except:
        st.sidebar.error("Backend Connection Failed")

st.sidebar.divider()
st.sidebar.header("📊 Fleet Status")
conn_status = st.sidebar.empty()

# --- 3. Main Interface Layout ---
col1, col2 = st.columns([3, 1])

with col1:
    st.subheader("Live Global Ground Track")
    # Using a container and a single placeholder for the map
    map_placeholder = st.empty()

with col2:
    st.subheader("📡 Ground Stations")
    st.dataframe(STATIONS, hide_index=True, use_container_width=True)
    
    st.divider()
    st.subheader("🚀 Maneuver Panel")
    
    # Logic to fetch satellite list for the dropdown
    sat_list = ["No Data"]
    try:
        # Short timeout to keep UI snappy
        status_res = requests.get(f"{API_URL}/api/status", timeout=1).json()
        sats = [str(s['id']) for s in status_res.get('satellites', [])]
        if sats:
            sat_list = sats
    except:
        pass

    selected_sat = st.selectbox("Select Satellite ID", sat_list)
    
    if st.button("Execute Transverse Burn"):
        if selected_sat != "No Data":
            try:
                res = requests.post(f"{API_URL}/api/maneuver/schedule", json={"id": selected_sat}, timeout=2)
                if res.status_code == 200:
                    st.success(f"Burn Complete: {selected_sat}")
                    st.balloons()
            except:
                st.error("Command failed.")
        else:
            st.error("Select a valid satellite.")

# --- 4. The Stable Update Loop ---
# This loop specifically updates the map_placeholder without re-running the entire script
while True:
    try:
        response = requests.get(f"{API_URL}/api/status", timeout=1)
        if response.status_code == 200:
            data = response.json()
            conn_status.success("📡 SYSTEM: ONLINE")
            
            satellites = data.get('satellites', [])
            if satellites:
                sat_df = pd.DataFrame(satellites)
                
                # Render the map into the persistent placeholder
                map_placeholder.pydeck_chart(pdk.Deck(
                    # 'map_style=None' or a static style prevents tile-reloading flicker
                    map_style=None, 
                    initial_view_state=st.session_state.view_state,
                    layers=[
                        # Satellite Layer (Red)
                        pdk.Layer(
                            'ScatterplotLayer',
                            data=sat_df,
                            get_position='[lon, lat]',
                            get_color='[255, 70, 70, 200]',
                            get_radius=250000,
                        ),
                        # Ground Station Layer (Blue)
                        pdk.Layer(
                            'ScatterplotLayer',
                            data=STATIONS,
                            get_position='[lon, lat]',
                            get_color='[0, 150, 255, 200]',
                            get_radius=200000,
                        ),
                    ],
                    tooltip={"text": "ID: {id}\nLat: {lat}\nLon: {lon}"}
                ))
            else:
                map_placeholder.info("Waiting for initial telemetry...")
        else:
            conn_status.error("Backend Logic Error")
            
    except Exception as e:
        conn_status.error("❌ CONNECTION: OFFLINE")
    
    # Sleep for 20 seconds. 
    
    time.sleep(20)