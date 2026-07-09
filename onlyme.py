import streamlit as st
import numpy as np

# Set up the app layout
st.set_page_config(page_title="Logistics Multiplier", layout="centered")

st.title("Environmental & Travel Multiplier")
st.write("Calculates independent schedule-adjusted scalars (M_off, M_def) without applying institutional weights or regressing to league averages.")

# --- INPUT SECTION ---
st.header("1. Environmental Stressors")
col1, col2 = st.columns(2)

with col1:
    temp_c = st.number_input("Temperature (°C)", min_value=10.0, max_value=50.0, value=25.0, step=1.0)
    rh_pct = st.number_input("Relative Humidity (%)", min_value=0.0, max_value=100.0, value=50.0, step=1.0)
    is_sunny = st.toggle("Daytime / Sunny Conditions", value=True)

with col2:
    altitude_m = st.number_input("Altitude (meters)", min_value=0, max_value=4500, value=0, step=50)
    acclimatized = st.toggle("Team is Acclimatized", value=False)

st.header("2. Travel Logistics")
col3, col4 = st.columns(2)

with col3:
    flight_hours = st.number_input("Flight Duration (hours)", min_value=0.0, max_value=24.0, value=0.0, step=0.5)
    transport_type = st.radio("Transport Type", ["Charter Flight", "Commercial / Bus"])

with col4:
    tz_crossed = st.number_input("Time Zones Crossed", min_value=0, max_value=12, value=0, step=1)
    direction = st.radio("Direction of Travel", ["Eastward", "Westward", "North/South (No Change)"])
    days_acc = st.number_input("Days Acclimatizing Before Kickoff", min_value=0, max_value=14, value=1, step=1)


# --- MATHEMATICAL ENGINE ---

# 1. Environmental Penalty (WBGT & Altitude)
def calculate_wbgt(temp, rh, sunny):
    tw = (temp * np.arctan(0.151977 * (rh + 8.313659)**0.5) +
          np.arctan(temp + rh) - np.arctan(rh - 1.676331) +
          0.00391838 * (rh**1.5) * np.arctan(0.023101 * rh) - 4.686035)
    tg_approx = temp + 3.0 
    if sunny:
        return (0.7 * tw) + (0.2 * tg_approx) + (0.1 * temp)
    return (0.7 * tw) + (0.3 * temp)

wbgt = calculate_wbgt(temp_c, rh_pct, is_sunny)
delta_heat = 0.005 * (max(0, wbgt - 26.0)**2)
delta_alt = 0.00005 * max(0, altitude_m - 1000)

# Zero out environmental penalty if acclimatized
delta_env = 0.0 if acclimatized else (delta_heat + delta_alt)

# 2. Travel Penalty (Distance & Circadian)
gamma = 0.005 if transport_type == "Charter Flight" else 0.008
d_f = gamma * (max(0, flight_hours - 3)**1.5)

if direction == "Eastward":
    kappa = 0.06
elif direction == "Westward":
    kappa = 0.04
else:
    kappa = 0.0

c_f = kappa * max(0, tz_crossed - days_acc)

# Total Stress Factor
tsf = delta_env + d_f + c_f

# 3. Final Multipliers
m_off = max(0.60, 1.0 - tsf)
m_def = min(1.50, 1.0 + (1.25 * tsf))


# --- OUTPUT SECTION ---
st.divider()
st.header("Final Output Scalars")

col5, col6 = st.columns(2)
with col5:
    st.metric("Offensive Multiplier (M_off)", f"{m_off:.3f}")
    st.caption("Multiply against schedule-adjusted xG created.")
with col6:
    st.metric("Defensive Multiplier (M_def)", f"{m_def:.3f}")
    st.caption("Multiply against schedule-adjusted xG conceded.")
    
st.write(f"*Calculated WBGT: {wbgt:.1f}°C | Total Stress Factor: {tsf:.3f}*")
