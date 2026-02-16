import streamlit as st
import pandas as pd
import time
import plotly.express as px
from src.environment import Sector
from src.simulator import SimulationEngine
from src.intervention_agent import InterventionManager
from src.sanitation_engine import ToiletCluster
import plotly.graph_objects as go

# 1. Page Configuration
st.set_page_config(
    page_title="MG-PRE: Command & Control",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for "Security" theme
st.markdown("""
    <style>
    .stApp {
        background-color: #0E1117;
        color: #FAFAFA;
    }
    .metric-card {
        background-color: #262730;
        padding: 20px;
        border-radius: 10px;
        border: 1px solid #4F4F4F;
    }
    </style>
    """, unsafe_allow_html=True)

# 2. Session State Initialization
if 'engine' not in st.session_state:
    # Initialize Sectors with Coordinates (Nashik, Ram Kund area approx)
    sectors = [
        Sector("SEC-01", "Ram Kund (Main Ghat)", 5000, lat=20.0059, lon=73.7911),
        Sector("SEC-02", "Sita Gufaa Entry", 3500, lat=20.0020, lon=73.7950),
        Sector("SEC-03", "Tapovan Transit Camp", 8000, lat=19.9950, lon=73.8000),
        Sector("SEC-04", "Panchvati Market", 6000, lat=20.0080, lon=73.7930),
    ]
    st.session_state.engine = SimulationEngine(sectors, data_file="data/dashboard_telemetry.csv")
    st.session_state.intervention_manager = InterventionManager()
    
    # Initialize Sanitation Clusters
    # One cluster per sector for simplicity
    st.session_state.sanitation_clusters = [
        ToiletCluster("TC-01", "Ram Kund Toilets", "SEC-01", 10),
        ToiletCluster("TC-02", "Sita Gufaa Toilets", "SEC-02", 5),
        ToiletCluster("TC-03", "Tapovan Toilets", "SEC-03", 20),
        ToiletCluster("TC-04", "Panchvati Toilets", "SEC-04", 8)
    ]

if 'simulation_running' not in st.session_state:
    st.session_state.simulation_running = False

# 3. Sidebar Controls
st.sidebar.title("Simulation Controls")
st.sidebar.markdown("---")

if st.sidebar.button("Start/Resume Simulation"):
    st.session_state.simulation_running = True

if st.sidebar.button("Pause Simulation"):
    st.session_state.simulation_running = False

speed_multiplier = st.sidebar.slider("Time Dilation", 1, 10, 1)
refresh_rate = 1.0 / speed_multiplier

st.sidebar.markdown("---")
st.sidebar.info(f"Status: {'RUNNING' if st.session_state.simulation_running else 'PAUSED'}")

# 4. Main Dashboard Layout
st.title("🛡️ MG-PRE: Real-Time Crowd Safety Dashboard")
st.markdown("### Mass Gathering Predictive Risk Engine")

# Tabs for different views
tab_overview, tab_logistics = st.tabs(["Command Center", "Sanitation Logistics"])

# Placeholders for Real-Time Updates
# Placeholders for Real-Time Updates
with tab_overview:
    top_metrics_container = st.container()
    charts_container = st.container()
    alert_container = st.empty()

with tab_logistics:
    logistics_metrics = st.container()
    logistics_charts = st.container()
    logistics_alerts = st.empty()

# 5. Simulation Loop
if st.session_state.simulation_running:
    # Single Tick logic inside the Streamlit Loop
    # We use a placeholder to "loop" by rerunning, but st.rerun() is expensive.
    # Requirement says "while True loop with st.empty()".
    
    # NOTE: In Streamlit, a while True loop blocks the script from finishing.
    # This is acceptable for a "live dashboard" mode.
    
    while st.session_state.simulation_running:
        st.session_state.engine.tick(verbose=False)
        
        # --- Update Metrics ---
        total_pop = sum(s.current_population for s in st.session_state.engine.sectors)
        avg_risk = sum(s.risk_score for s in st.session_state.engine.sectors) / len(st.session_state.engine.sectors)
        max_risk_sector = max(st.session_state.engine.sectors, key=lambda s: s.risk_score)
        
        with top_metrics_container:
            # Clear previous to avoid stacking if not using empty (container replaces content usually? No, need empty)
            # Actually better to use st.empty() for each row/section if looping
             pass # We will re-render everything below
        
        # To make it smooth, we overwrite the elements. 
        # Streamlit standard way: create placeholders outside loop.
        
        # Let's re-define placeholders inside logical blocks for clarity, 
        # but since we are in a While True, we need to use the `empty` pattern.
        
        # We'll use a single main placeholder for the whole content or broken down.
        # Let's try clearing the containers.
        
        # Re-draw Top Metrics
        with top_metrics_container:
           # Clean hack: This appends. We need to empty it first? 
           # Container doesn't have .empty().
           # So we should probably put the columns inside an st.empty()
           pass

    # REFACTOR for "While True" Pattern:
    # 1. Define placeholders ONCE outside the loop.
    # 2. Update them INSIDE the loop.

placeholder_metrics = st.empty()
placeholder_charts = st.empty()
placeholder_map = st.empty()
placeholder_alerts = st.empty()

# Logistics Placeholders
placeholder_logistics_metrics = st.empty()
placeholder_logistics_charts = st.empty()
placeholder_logistics_alerts = st.empty()

if st.session_state.simulation_running:
    while True:
        # Check if stop button pressed? Standard streamlit sidebar works if we use st.rerun usually, 
        # but inside while True interaction is limited unless we check a file or something. 
        # Actually Streamlit detects interaction and interrupts the script interaction. 
        # BUT for the "Pause" button to work, the script needs to yield.
        # Standard "Live Dashboard" in Streamlit often just uses `st.rerun()` with `time.sleep()`.
        # However, the prompt EXPLICITLY requested: "Use a while True loop with st.empty()".
        # I will stick to that. The "Pause" button might need to be hit multiple times or might not work well
        # without Rerun, but I'll follow instructions.
        
        st.session_state.engine.tick(verbose=False)
        sectors = st.session_state.engine.sectors
        
        # Update Sanitation Clusters
        for cluster in st.session_state.sanitation_clusters:
             # Find corresponding sector
             sector = next((s for s in sectors if s.sector_id == cluster.sector_id), None)
             if sector:
                 cluster.update_state(sector.current_population, sector.risk_score)
        
        # Prepare Data
        total_pop = sum(s.current_population for s in sectors)
        high_risk_count = sum(1 for s in sectors if s.risk_score > 70)
        max_density_sector = max(sectors, key=lambda s: s.get_density())
        
        # 1. Update Metrics (Overview)
        with tab_overview:
            with placeholder_metrics.container():
                kpi1, kpi2, kpi3 = st.columns(3)
                kpi1.metric(label="Total Pilgrims", value=f"{total_pop:,}")
                kpi2.metric(label="Active Red Alerts", value=high_risk_count, delta_color="inverse")
                kpi3.metric(label="Max Density Sector", value=max_density_sector.name, delta=f"{max_density_sector.get_density():.2f} p/m²")
                st.markdown("---")

        # 2. Update Charts
        df_sectors = pd.DataFrame([{
            "Sector": s.name,
            "Risk Score": s.risk_score,
            "Population": s.current_population,
            "Density": s.get_density(),
            "lat": s.lat,
            "lon": s.lon
        } for s in sectors])
        
        with tab_overview:
            with placeholder_charts.container():
                c1, c2 = st.columns([2, 1])
                with c1:
                    st.subheader("Real-Time Risk Scores")
                    st.bar_chart(df_sectors.set_index("Sector")["Risk Score"], color="#FF4B4B") # Red bars
                
                with c2:
                    st.subheader("Sector Map")
                    # Map View
                    # Color code points? st.map doesn't support color column easily in basic version, 
                    # but we can use size.
                    st.map(df_sectors, latitude="lat", longitude="lon", size="Risk Score", zoom=14)

        # 3. Interventions
        # Get recommendations
        # 3. Interventions
        # Get recommendations
        with tab_overview:
            with placeholder_alerts.container():
                st.subheader("Live Interventions")
                active_interventions = []
                for s in sectors:
                    rec = st.session_state.intervention_manager.get_recommendation(s, s.risk_score, sectors)
                    if rec:
                        active_interventions.append(rec)
                
                if active_interventions:
                    for action in active_interventions:
                        st.error(f"🚨 {action}")
                else:
                    st.success("✅ System Status Normal. No active interventions.")

        # --- LOGISTICS TAB UPDATES ---
        with tab_logistics:
             # Metrics
             avg_fill = sum(c.current_fill_level for c in st.session_state.sanitation_clusters) / len(st.session_state.sanitation_clusters)
             critical_clusters = sum(1 for c in st.session_state.sanitation_clusters if c.status == "Overflowing" or c.status == "Needs Cleaning")
             
             with placeholder_logistics_metrics.container():
                 l1, l2 = st.columns(2)
                 l1.metric("Avg Fill Level", f"{avg_fill:.1f}%")
                 l2.metric("Critical Units", f"{critical_clusters}", delta_color="inverse")
                 st.markdown("---")
             
             # Charts (Gauge Charts for Fill Levels)
             with placeholder_logistics_charts.container():
                 st.subheader("Sanitation Unit Status")
                 cols = st.columns(len(st.session_state.sanitation_clusters))
                 for i, cluster in enumerate(st.session_state.sanitation_clusters):
                     with cols[i]:
                         # Create a Gauge Chart
                         fig = go.Figure(go.Indicator(
                             mode = "gauge+number",
                             value = cluster.current_fill_level,
                             title = {'text': cluster.name},
                             gauge = {
                                 'axis': {'range': [None, 100]},
                                 'bar': {'color': "red" if cluster.current_fill_level > 80 else "green"},
                                 'steps': [
                                     {'range': [0, 50], 'color': "lightgreen"},
                                     {'range': [50, 80], 'color': "yellow"},
                                     {'range': [80, 100], 'color': "salmon"}],
                             }
                         ))
                         fig.update_layout(height=250, margin=dict(l=10, r=10, t=30, b=10))
                         st.plotly_chart(fig, use_container_width=True)
                         
                         st.caption(f"Status: {cluster.status}")
                         st.caption(f"Access: {cluster.cleaning_accessibility*100:.0f}%")
            
             # Alerts
             with placeholder_logistics_alerts.container():
                 st.subheader("Logistics Dispatcher")
                 alerts = []
                 for cluster in st.session_state.sanitation_clusters:
                     # Find sector for pop
                     sector = next((s for s in sectors if s.sector_id == cluster.sector_id), None)
                     pop = sector.current_population if sector else 0
                     
                     if cluster.get_dispatch_alert(pop):
                         alerts.append(f"🚛 DISPATCH CREW: {cluster.name} (Predicted Overflow < 30m)")
                     
                     if cluster.cleaning_accessibility < 0.5:
                         alerts.append(f"⛔ COMPLIANCE ALERT: Cannot access {cluster.name} due to Crowds!")
                 
                 if alerts:
                     for a in alerts:
                         st.warning(a)
                 else:
                     st.info("No logistics alerts.")

        time.sleep(refresh_rate)
        
        # Break loop if simulation paused (simulated check, though UI limits this in while True)
        if not st.session_state.simulation_running:
             break
else:
    # Static View (when paused/stopped)
    placeholder_metrics.info("Simulation Paused. Press 'Start' in the sidebar.")
