"""Interactive Streamlit dashboard for the Approximate QFT research project."""

import importlib.util
import os
import sys

import streamlit as st

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(PROJECT_ROOT, "results", "experiment_results.csv")
VENV_STREAMLIT = os.path.join(PROJECT_ROOT, ".venv", "Scripts", "streamlit.exe")

st.set_page_config(
    page_title="Approximate QFT Research",
    page_icon="⚛",
    layout="wide",
)

if importlib.util.find_spec("qiskit") is None or importlib.util.find_spec("qiskit_aer") is None:
    st.error(
        f"This dashboard was launched with `{sys.executable}`, which is missing the project's "
        "virtual environment packages (`qiskit`, `qiskit-aer`).\n\n"
        "Please close this window and double-click **`launch_app.bat`** in the project folder "
        f"(or run `\"{VENV_STREAMLIT}\" run app.py`)."
    )
    st.stop()

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

# Guard legacy xarray installs if an external NumPy 2.x environment imports plotly.express.
if not hasattr(np, "unicode_"):
    np.unicode_ = np.str_

import plotly.express as px  # noqa: E402

from src.experiment_runner import run_experiment_grid  # noqa: E402
from src.noise_models import NOISE_CONFIGS  # noqa: E402

st.title("Approximate QFT and QPE Under Noise")
st.caption("Interactive quantum-circuit simulation and complexity comparison")

with st.sidebar:
    st.header("Experiment settings")
    qubits = st.multiselect(
        "Counting qubits",
        options=[3, 4, 5, 6, 7],
        default=[3, 4, 5],
    )
    levels = st.multiselect(
        "Approximation levels",
        options=[0, 1, 2, 3, 4, 5],
        default=[0, 1, 2, 3, 4, 5],
    )
    noises = st.multiselect(
        "Noise configurations",
        options=list(NOISE_CONFIGS),
        default=["ideal", "low", "medium"],
    )
    phi = st.slider("Known eigenphase phi", 0.0, 0.999, 0.375, 0.001)
    tolerance = st.slider("Success tolerance", 0.001, 0.25, 1 / 16, 0.001)
    shots = st.select_slider("Measurement shots", options=[256, 512, 1024, 2048, 4096, 8192], value=2048)
    seed = st.number_input("Random seed", min_value=1, max_value=999999, value=12345)
    run_button = st.button("Run simulation", type="primary", width="stretch")


if run_button:
    if not qubits or not levels or not noises:
        st.error("Select at least one qubit count, approximation level, and noise configuration.")
    else:
        with st.spinner("Running Aer simulations..."):
            try:
                frame = run_experiment_grid(
                    counting_qubits=qubits,
                    levels=levels,
                    noises=noises,
                    shots=shots,
                    phi=phi,
                    tolerance=tolerance,
                    seed=int(seed),
                )
                st.session_state["experiment_frame"] = frame
                st.success("Simulation complete.")
            except Exception as exc:
                st.exception(exc)

frame = st.session_state.get("experiment_frame")
if frame is None and os.path.exists(CSV_PATH):
    frame = pd.read_csv(CSV_PATH)

if frame is None or frame.empty:
    st.info("Configure the experiment and click **Run simulation**.")
    st.stop()

filtered_noise = st.multiselect(
    "Filter noise in charts",
    options=sorted(frame["noise"].unique()),
    default=sorted(frame["noise"].unique()),
)
filtered = frame[frame["noise"].isin(filtered_noise)].copy()

metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
metric_col1.metric("Configurations", len(filtered))
metric_col2.metric("Lowest phase error", f"{filtered['absolute_phase_error'].min():.4f}")
metric_col3.metric("Highest success", f"{filtered['success_probability'].max():.1%}")
metric_col4.metric("Maximum gate reduction", f"{filtered['gate_reduction_percent'].max():.1f}%")

tab1, tab2, tab3, tab4 = st.tabs(["Accuracy", "Circuit Complexity", "Trade-off", "Data"])

with tab1:
    col1, col2 = st.columns(2)
    with col1:
        fig = px.line(
            filtered,
            x="cutoff",
            y="absolute_phase_error",
            color="noise",
            line_dash="approximation_level",
            markers=True,
            title="Approximation cutoff vs circular phase error",
        )
        fig.update_xaxes(title="Cutoff (radians)")
        fig.update_yaxes(title="Absolute phase error")
        st.plotly_chart(fig, width="stretch")
    with col2:
        fig = px.line(
            filtered,
            x="approximation_level",
            y="success_probability",
            color="noise",
            markers=True,
            title="Success probability across approximation levels",
        )
        fig.update_yaxes(range=[0, 1], title="Success probability")
        st.plotly_chart(fig, width="stretch")

with tab2:
    col1, col2 = st.columns(2)
    with col1:
        fig = px.line(
            filtered,
            x="approximation_level",
            y="depth",
            color="noise",
            markers=True,
            title="Circuit depth by approximation level",
        )
        st.plotly_chart(fig, width="stretch")
    with col2:
        fig = px.line(
            filtered,
            x="cutoff",
            y="removed_controlled_rotations",
            markers=True,
            title="Cutoff vs removed controlled rotations",
        )
        st.plotly_chart(fig, width="stretch")

with tab3:
    fig = px.scatter(
        filtered,
        x="gate_reduction_percent",
        y="absolute_phase_error",
        color="noise",
        size="num_qubits",
        hover_data=["approximation_level", "depth", "success_probability"],
        title="Gate reduction vs phase-estimation accuracy loss",
    )
    fig.update_xaxes(title="Gate reduction (%)")
    fig.update_yaxes(title="Circular phase error")
    st.plotly_chart(fig, width="stretch")

    heatmap = filtered.pivot_table(
        index="approximation_level",
        columns="noise",
        values="absolute_phase_error",
        aggfunc="mean",
    )
    fig = px.imshow(
        heatmap,
        text_auto=".3f",
        aspect="auto",
        color_continuous_scale="Magma_r",
        labels={"color": "Phase error"},
        title="Mean phase error: approximation level vs noise",
    )
    st.plotly_chart(fig, width="stretch")

with tab4:
    st.dataframe(filtered, width="stretch", height=420)
    st.download_button(
        "Download CSV",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name="experiment_results.csv",
        mime="text/csv",
    )
