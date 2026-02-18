"""Streamlit frontend for the AI Digital Soil Health Card Generator."""

from io import StringIO
from typing import Dict, List, Tuple

import matplotlib.pyplot as plt
import streamlit as st

from soil_logic import (
    calculate_soil_health,
    detect_deficiencies,
    improvement_suggestions,
    recommend_crops,
)


def get_status_color(status: str) -> str:
    """Map health status to display color."""
    color_map: Dict[str, str] = {
        "Excellent": "#2e7d32",
        "Good": "#558b2f",
        "Moderate": "#ef6c00",
        "Poor": "#c62828",
    }
    return color_map.get(status, "#424242")


def normalize_for_comparison(value: float, optimal_low: float, optimal_high: float) -> float:
    """Normalize a value as percentage of optimal midpoint for readable comparison chart."""
    midpoint = (optimal_low + optimal_high) / 2
    if midpoint == 0:
        return 0.0
    return round((value / midpoint) * 100, 2)


def create_nutrient_chart(n: float, p: float, k: float, ph: float, oc: float) -> plt.Figure:
    """Create matplotlib bar chart with normalized values for fair visual comparison."""
    labels = ["N", "P", "K", "pH", "OC"]
    normalized_values = [
        normalize_for_comparison(n, 280, 560),
        normalize_for_comparison(p, 10, 25),
        normalize_for_comparison(k, 110, 280),
        normalize_for_comparison(ph, 6.0, 7.5),
        normalize_for_comparison(oc, 0.5, 0.75),
    ]

    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    bars = ax.bar(labels, normalized_values, color=["#42a5f5", "#66bb6a", "#ab47bc", "#ffa726", "#8d6e63"])

    ax.axhline(100, color="#455a64", linestyle="--", linewidth=1, label="Optimal midpoint (100%)")
    ax.set_title("Nutrient Comparison (Normalized to Optimal Midpoint)", fontsize=12, fontweight="bold")
    ax.set_ylabel("Relative Level (%)")
    ax.set_ylim(0, max(140, max(normalized_values) + 15))
    ax.grid(axis="y", linestyle="--", alpha=0.3)
    ax.legend(loc="upper right")

    for bar in bars:
        height = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            height + 1,
            f"{height:.1f}%",
            ha="center",
            va="bottom",
            fontsize=9,
        )

    plt.tight_layout()
    return fig


def build_text_report(
    n: float,
    p: float,
    k: float,
    ph: float,
    oc: float,
    percentage: float,
    status: str,
    issues: List[str],
    suggestions: List[str],
    crops: List[str],
) -> str:
    """Create a plain-text downloadable soil report."""
    buffer = StringIO()
    buffer.write("AI Digital Soil Health Card Report\n")
    buffer.write("=" * 40 + "\n")
    buffer.write(f"Nitrogen (N): {n}\n")
    buffer.write(f"Phosphorus (P): {p}\n")
    buffer.write(f"Potassium (K): {k}\n")
    buffer.write(f"pH: {ph}\n")
    buffer.write(f"Organic Carbon (OC): {oc}\n\n")

    buffer.write(f"Soil Health Score: {percentage}%\n")
    buffer.write(f"Health Status: {status}\n\n")

    buffer.write("Detected Issues:\n")
    buffer.writelines([f"- {item}\n" for item in issues] or ["- No major deficiencies detected\n"])

    buffer.write("\nImprovement Suggestions:\n")
    buffer.writelines([f"- {item}\n" for item in suggestions] or ["- Maintain current soil management practices\n"])

    buffer.write("\nRecommended Crops:\n")
    buffer.writelines([f"- {crop}\n" for crop in crops] or ["- No direct match, consider mixed cropping\n"])

    # TODO(Supabase): Save soil test history in PostgreSQL and relate to farmer profiles.
    # TODO(ML): Integrate prediction pipeline for crop yield and fertilizer optimization.

    return buffer.getvalue()


def run_analysis(n: float, p: float, k: float, ph: float, oc: float) -> Tuple[float, str, List[str], List[str], List[str]]:
    """Centralized analysis pipeline to keep UI logic lean and testable."""
    percentage, status = calculate_soil_health(n, p, k, ph, oc)
    issues = detect_deficiencies(n, p, k, ph, oc)
    suggestions = improvement_suggestions(issues)
    crops = recommend_crops(n, p, k, ph)
    return percentage, status, issues, suggestions, crops


def main() -> None:
    """Render Streamlit app."""
    st.set_page_config(page_title="AI Digital Soil Health Card Generator", layout="wide")

    st.title("🌱 AI Digital Soil Health Card Generator")
    st.caption("Local rule-based prototype with future-ready extension hooks.")

    with st.sidebar:
        st.header("🧪 Soil Input Parameters")
        n = st.slider("Nitrogen (N)", min_value=0, max_value=800, value=300)
        p = st.slider("Phosphorus (P)", min_value=0, max_value=60, value=15)
        k = st.slider("Potassium (K)", min_value=0, max_value=500, value=150)
        ph = st.slider("pH", min_value=0.0, max_value=14.0, value=6.5, step=0.1)
        oc = st.slider("Organic Carbon (OC)", min_value=0.0, max_value=2.0, value=0.6, step=0.01)

    percentage, status, issues, suggestions, crops = run_analysis(n, p, k, ph, oc)

    col_left, col_right = st.columns(2)

    with col_left:
        st.subheader("📊 Soil Health Overview")
        status_color = get_status_color(status)
        st.markdown(
            f"<h2 style='margin-bottom:0;'>Soil Health Score: <span style='color:{status_color};'>{percentage}%</span></h2>",
            unsafe_allow_html=True,
        )
        st.markdown(
            f"<h3 style='margin-top:0; color:{status_color};'>Status: {status}</h3>",
            unsafe_allow_html=True,
        )

        st.markdown("### ⚠️ Detected Deficiencies")
        if issues:
            st.write("\n".join([f"- {issue}" for issue in issues]))
        else:
            st.success("No major deficiencies detected.")

        st.markdown("### ✅ Improvement Suggestions")
        if suggestions:
            st.write("\n".join([f"- {item}" for item in suggestions]))
        else:
            st.info("No specific interventions needed. Maintain current practices.")

        st.markdown("### 🌾 Recommended Crops")
        st.write(", ".join(crops) if crops else "No exact crop match; consider mixed strategy.")

    with col_right:
        st.subheader("📈 Nutrient Visualization")
        st.pyplot(create_nutrient_chart(n, p, k, ph, oc), clear_figure=True)

    report_text = build_text_report(
        n=n,
        p=p,
        k=k,
        ph=ph,
        oc=oc,
        percentage=percentage,
        status=status,
        issues=issues,
        suggestions=suggestions,
        crops=crops,
    )

    st.download_button(
        label="📥 Download Soil Health Report (TXT)",
        data=report_text,
        file_name="soil_health_report.txt",
        mime="text/plain",
    )

    # TODO(Supabase): Add repository pattern and persistence service for farmers + soil records.
    # TODO(ML): Inject model service interfaces for inference and optimization workflows.


if __name__ == "__main__":
    main()