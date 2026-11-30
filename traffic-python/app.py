"""Streamlit app: Smart Traffic Signal Management System Based on Traffic Density.

Run locally:  streamlit run app.py
"""
import time

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from draw import draw_junction
from traffic_signal import BALANCED, FIXED_GREEN, LANES, UNBALANCED, Sim, run_hour

st.set_page_config(page_title="Smart Traffic Signal", layout="wide")
st.title("Smart Traffic Signal Management System")
st.caption("Green time set by live traffic density, compared with a fixed timer. Built with Python.")

# ---------------- sidebar controls ----------------
with st.sidebar:
    st.header("Controls")
    pattern = st.radio("Traffic pattern", ["Unbalanced", "Balanced", "Custom"])
    preset = {"Unbalanced": UNBALANCED, "Balanced": BALANCED, "Custom": UNBALANCED}[pattern]
    rates = [st.slider(f"{lane} (vehicles per minute)", 0.0, 14.0, float(preset[i]), 0.5,
                       key=f"{pattern}-{lane}", disabled=(pattern != "Custom"))
             for i, lane in enumerate(LANES)]
    mode_label = st.radio("Signal mode", ["Smart (density based)", f"Fixed timer ({FIXED_GREEN} s)"])
    mode = "smart" if mode_label.startswith("Smart") else "fixed"


def junction_info(sim):
    """Table of the live status of every lane."""
    return pd.DataFrame({
        "Lane": LANES,
        "Signal": [sim.signal_text(i) for i in range(4)],
        "Waiting vehicles": [len(sim.queues[i]) for i in range(4)],
        "Density": [round(sim.density(i), 1) for i in range(4)],
    })


@st.cache_data(show_spinner=False)
def hour_result(mode_name, rates_tuple):
    return run_hour(mode_name, list(rates_tuple))


tab_live, tab_compare = st.tabs(["Live junction", "Fixed vs smart (1 hour)"])

# ---------------- live junction ----------------
with tab_live:
    left, right = st.columns([1, 1])
    with left:
        seconds = st.slider("Simulated time (seconds)", 0, 1800, 300, step=10)
        play = st.button("Play the next 60 seconds")
        frame = st.empty()
        sim = Sim(mode, rates)
        sim.run_until(seconds)
        fig = draw_junction(sim)
        frame.pyplot(fig)
        plt.close(fig)
    with right:
        c1, c2, c3 = st.columns(3)
        c1.metric("Vehicles passed", sim.passed)
        c2.metric("Average wait", f"{sim.average_wait():.1f} s")
        c3.metric("Current green", f"{sim.green:.1f} s")
        st.dataframe(junction_info(sim), hide_index=True, use_container_width=True)
        st.caption("Density = sum of vehicle weights (bike 0.5, car 1, bus 2.5). "
                   "Green time = 10 s + (lane density / total density) x 60 s, at most 60 s.")
    if play:
        for _ in range(30):                      # 30 frames of 2 seconds each
            sim.run_until(sim.t + 2)
            fig = draw_junction(sim)
            frame.pyplot(fig)
            plt.close(fig)
            time.sleep(0.15)

# ---------------- comparison ----------------
with tab_compare:
    st.write("Both signals get exactly the same vehicles for one hour (3600 s).")
    if st.button("Run comparison", type="primary"):
        fixed, smart = hour_result("fixed", tuple(rates)), hour_result("smart", tuple(rates))
        gain = (fixed["avg_wait"] - smart["avg_wait"]) / fixed["avg_wait"] * 100 if fixed["avg_wait"] else 0
        m1, m2, m3 = st.columns(3)
        m1.metric("Average wait, fixed", f"{fixed['avg_wait']} s")
        m2.metric("Average wait, smart", f"{smart['avg_wait']} s", f"{-gain:.0f}%", delta_color="inverse")
        m3.metric("Vehicles passed (fixed / smart)", f"{fixed['passed']} / {smart['passed']}")
        table = pd.DataFrame({
            "Measure": ["Average waiting time (s)", "Longest queue in one lane", "Vehicles passed", "Still waiting at the end"],
            "Fixed": [fixed["avg_wait"], fixed["max_queue"], fixed["passed"], fixed["still_waiting"]],
            "Smart": [smart["avg_wait"], smart["max_queue"], smart["passed"], smart["still_waiting"]],
        })
        st.dataframe(table, hide_index=True, use_container_width=True)
        minutes = [5 * (i + 1) for i in range(len(fixed["series"]))]
        st.line_chart(pd.DataFrame({"Fixed timer": fixed["series"], "Smart signal": smart["series"]}, index=minutes))
        st.caption("Average waiting time so far (seconds) against simulated minutes. "
                   "Smart signals help most when traffic is unbalanced; with balanced traffic a fixed timer can be as good.")
    else:
        st.info("Choose a traffic pattern in the sidebar and press 'Run comparison'.")
