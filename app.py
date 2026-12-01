import os
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Adaptive Multi-Agent System Dashboard", layout="wide")

st.title("🛰️ Adaptive Multi-Agent System: Thesis Dashboard")
st.markdown("**Space Telemetry (NASA NEO) & Adaptive Sound Anomaly Detection System**")

# ১. Agent Performance Summary
st.header("1. Agent Performance Summary")
col1, col2 = st.columns(2)

with col1:
    st.subheader("🚀 Space Agent Metrics")
    if os.path.exists("results/tables/space_agent_metrics.csv"):
        st.dataframe(pd.read_csv("results/tables/space_agent_metrics.csv"), use_container_width=True)

with col2:
    st.subheader("🔊 Sound Agent Metrics")
    if os.path.exists("results/tables/sound_agent_metrics.csv"):
        st.dataframe(pd.read_csv("results/tables/sound_agent_metrics.csv"), use_container_width=True)

# ২. Shared Adaptive Manager: Live Decision Logs
st.header("2. Shared Adaptive Manager: Live Decision Logs (400 Events)")
if os.path.exists("results/tables/adaptive_system_logs.csv"):
    logs_df = pd.read_csv("results/tables/adaptive_system_logs.csv")
    
    log_col1, log_col2 = st.columns([1.3, 1])
    with log_col1:
        st.subheader("Recent System Logs")
        st.dataframe(logs_df.head(15), use_container_width=True)

    with log_col2:
        st.subheader("Adaptive Mode Distribution")
        mode_counts = logs_df["Active_Mode"].value_counts()
        
        fig, ax = plt.subplots(figsize=(6, 4))
        bars = ax.bar(mode_counts.index, mode_counts.values, width=0.5, color=["#2980b9", "#27ae60", "#e67e22"])
        ax.set_ylabel("Number of Tasks Processed")
        ax.set_title("Multi-Agent Task & Mode Distribution")
        ax.set_ylim(0, max(mode_counts.values) * 1.2)
        
        for bar in bars:
            yval = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2, yval + 4, f"{int(yval)}", ha="center", fontweight="bold", fontsize=11)
        
        plt.xticks(rotation=15)
        st.pyplot(fig)

# ৩. Visual Results & Thesis Graphs
st.header("3. Evaluation Graphs & Visual Evidence")
g_col1, g_col2 = st.columns(2)

with g_col1:
    if os.path.exists("results/graphs/space_confusion_matrix.png"):
        st.image("results/graphs/space_confusion_matrix.png", caption="Space Agent Confusion Matrix")
    if os.path.exists("results/graphs/space_feature_importance.png"):
        st.image("results/graphs/space_feature_importance.png", caption="Space Agent Feature Importance")

with g_col2:
    if os.path.exists("results/graphs/sound_confusion_matrix.png"):
        st.image("results/graphs/sound_confusion_matrix.png", caption="Sound Agent Confusion Matrix")
    if os.path.exists("results/graphs/sound_adaptive_filtering_comparison.png"):
        st.image("results/graphs/sound_adaptive_filtering_comparison.png", caption="Adaptive Filtering Accuracy Gain")
#for running the whole code: streamlit run dashboard/app.py