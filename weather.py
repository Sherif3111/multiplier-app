import streamlit as st
import numpy as np

# Set up the app layout
st.set_page_config(page_title="Weather Multiplier", layout="centered")

st.title("Environmental Match Multiplier")
st.write("Calculates independent scalars (M_off, M_def) based purely on heat, humidity, and altitude. No regression to league averages.")

# --- INPUT SECTION ---
st.header("Match Conditions")
col1, col2 = st.columns(2)

with col1:
    temp_c = st.number_input("Temperature (°C)", min_value=10.0, max_value=50.0, value=25.0, step=1.0)
    rh_pct = st.number_input("Relative Humidity (%)", min_value=0.0, max_value=100.0, value=50.0, step=1.0)
    is_sunny = st.toggle("Daytime / Sunny Conditions", value=True)

with col2:
    altitude_m = st.number_input("Altitude (meters)", min_value=0, max_value=4500, value=0, step=50)
    acclimatized = st.toggle("Team is Acclimatized", value=False)


# --- MATHEMATICAL ENGINE ---

def calculate_wbgt(temp, rh, sunny):
    # Stull empirical formula for wet-bulb calculation
    tw = (temp * np.arctan(0.151977 * (rh + 8.313659)**0.5) +
          np.arctan(temp + rh) - np.arctan(rh - 1.676331) +
          0.00391838 * (rh**1.5) * np.arctan(0.023101 * rh) - 4.686035)
    
    tg_approx = temp + 3.0 
    if sunny:
        return (0.7 * tw) + (0.2 * tg_approx) + (0.1 * temp)
    return (0.7 * tw) + (0.3 * temp)

wbgt = calculate_wbgt(temp_c, rh_pct, is_sunny)

# Heat penalty is non-linear (squared) once past the 26C threshold
delta_heat = 0.005 * (max(0, wbgt - 26.0)**2)

# Altitude penalty scales linearly past 1000m
delta_alt = 0.00005 * max(0, altitude_m - 1000)

# Zero out environmental penalty if acclimatized
delta_env = 0.0 if acclimatized else (delta_heat + delta_alt)

# Final Multipliers
m_off = max(0.60, 1.0 - delta_env)
m_def = min(1.50, 1.0 + (1.25 * delta_env))


# --- OUTPUT SECTION ---
st.divider()
st.header("Final Output Scalars")

col3, col4 = st.columns(2)
with col3:
    st.metric("Offensive Multiplier (M_off)", f"{m_off:.3f}")
    st.caption("Apply to independent baseline xG created.")
with col4:
    st.metric("Defensive Multiplier (M_def)", f"{m_def:.3f}")
    st.caption("Apply to independent baseline xG conceded.")
    
st.write(f"*Calculated WBGT: {wbgt:.1f}°C | Total Environmental Penalty: {delta_env:.3f}*")
