import streamlit as st
import pandas as pd
import numpy as np

# Configure the page layout
st.set_page_config(page_title="Replacement Multiplier Calculator", layout="centered")

st.title("Football Replacement Multiplier")
st.markdown("Calculate the structural drop-off between an absent starter and their replacement using schedule-adjusted P90 metrics.")

st.divider()

# Set up side-by-side columns for data entry
col1, col2 = st.columns(2)

with col1:
    st.subheader("Absent Player (Baseline)")
    absent_npxg = st.number_input("Absent npxG P90", min_value=0.0, value=0.45, step=0.01)
    absent_xa = st.number_input("Absent xA P90", min_value=0.0, value=0.20, step=0.01)
    absent_xt = st.number_input("Absent xT P90", min_value=0.0, value=0.15, step=0.01)

with col2:
    st.subheader("Replacement Player")
    st.caption("Use schedule-adjusted P90s")
    rep_npxg = st.number_input("Replacement npxG P90", min_value=0.0, value=0.28, step=0.01)
    rep_xa = st.number_input("Replacement xA P90", min_value=0.0, value=0.12, step=0.01)
    rep_xt = st.number_input("Replacement xT P90", min_value=0.0, value=0.08, step=0.01)

st.divider()

# Tactical Gravity Adjustment
st.subheader("Tactical Structural Adjustment")
talisman_gravity = st.slider(
    "Talisman Gravity Index", 
    min_value=0.80, 
    max_value=1.00, 
    value=1.00, 
    step=0.01,
    help="Leave at 1.00 for standard players. Lower the index if the absent player is a focal point whose absence allows the opponent to play a more aggressive defensive shape."
)

# --- MATHEMATICAL ENGINE ---

# Sum the totals
absent_total = absent_npxg + absent_xa + absent_xt
rep_total = rep_npxg + rep_xa + rep_xt

# Calculate Multipliers (with basic error handling for division by zero)
if absent_total > 0:
    base_multiplier = rep_total / absent_total
else:
    base_multiplier = 1.0

final_multiplier = base_multiplier * talisman_gravity

# --- VISUAL OUTPUTS ---

st.divider()
st.subheader("Results")

# Display the final multiplier prominently
st.metric(
    label="Final Adjusted Multiplier", 
    value=f"{final_multiplier:.3f}", 
    delta=f"{(final_multiplier - 1) * 100:.1f}% Impact on Team xG",
    delta_color="normal"
)

# Prepare data for the side-by-side comparison chart
chart_data = pd.DataFrame({
    'Metric': ['npxG', 'xA', 'xT'],
    'Absent Player': [absent_npxg, absent_xa, absent_xt],
    'Replacement Player': [rep_npxg, rep_xa, rep_xt]
})

# Melt the dataframe so Streamlit can chart it natively via Altair/bar_chart
chart_data_melted = chart_data.melt(id_vars='Metric', var_name='Player', value_name='P90 Output')

st.markdown("### Metric Breakdown")
st.bar_chart(
    chart_data, 
    x="Metric", 
    y=["Absent Player", "Replacement Player"],
    color=["#ff4b4b", "#0068c9"],
    stack=False
)
