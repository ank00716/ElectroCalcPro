"""ElectroCalc Pro - browser-based interface powered by the existing calculator engine."""
from __future__ import annotations

import matplotlib.pyplot as plt
import streamlit as st

import engine
from core import execute

st.set_page_config(
    page_title="ElectroCalcPro | Electrical Engineering Toolkit",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Theme and page styling
st.markdown("""
<style>
    .block-container {max-width: 1180px; padding-top: 2rem; padding-bottom: 3rem;}
    .hero {padding: 1.35rem 1.5rem; border-radius: 18px;
           background: linear-gradient(115deg, #10213f 0%, #164e63 55%, #087e8b 100%);
           color: white; margin-bottom: 1.2rem;}
    .hero h1 {color: white; margin: 0; font-size: 2.15rem;}
    .hero p {color: #d9f4f5; margin: .35rem 0 0 0;}
    div[data-testid="stMetric"] {background: rgba(128,128,128,.08); padding: .8rem; border-radius: 12px;}
    .small-muted {opacity: .75; font-size: .9rem;}
</style>
""", unsafe_allow_html=True)

CATEGORIES = engine.CATEGORIES
CATEGORY_NAMES = [c[0] for c in CATEGORIES]

with st.sidebar:
    st.markdown("# ⚡ ElectroCalcPro")
    st.caption("Electronic Engineering Toolkit")
    st.divider()
    category = st.selectbox("Calculator category", CATEGORY_NAMES)
    category_calcs = engine.in_category(category)
    query = st.text_input("Search calculators", placeholder="e.g. Ohm, resistor, diode")
    if query.strip():
        matches = engine.search(query)
        matches = [c for c in matches if c.category == category]
        if not matches:
            matches = engine.search(query)
        available = matches
    else:
        available = category_calcs
    if not available:
        st.warning("No calculators found. Try another search or category.")
        selected_key = None
    else:
        labels = {f"{c.icon}  {c.name}": c.key for c in available}
        selected_label = st.selectbox("Choose calculator", list(labels.keys()))
        selected_key = labels[selected_label]
    st.divider()
    st.markdown("**Included categories**")
    for name, icon, _desc in CATEGORIES:
        st.caption(f"{icon}  {name}")
    st.divider()
    st.caption(f"{len(engine.REGISTRY)} calculators available")

st.markdown("""
<div class="hero">
  <h1>⚡ ElectroCalcPro</h1>
  <p>Practical electrical and electronics calculations, formulas, steps and waveform plots.</p>
</div>
""", unsafe_allow_html=True)

if selected_key is None:
    st.info("Choose a category or search for a calculator in the sidebar.")
    st.stop()

calc = engine.get(selected_key)
left, right = st.columns([1.15, .85], gap="large")
with left:
    st.subheader(f"{calc.icon}  {calc.name}")
    st.write(calc.desc)
    st.caption("Enter values below. SI prefixes such as 4.7k, 100n, 2.2m and 10u are supported.")
    with st.form(f"calc_form_{calc.key}"):
        raw = {}
        for field in calc.fields:
            label = field.label + (" (optional)" if field.optional else "")
            if field.kind == "choice":
                options = field.options
                if field.parent:
                    parent_value = raw.get(field.parent)
                    options = options.get(parent_value, []) if isinstance(options, dict) else options
                if not options:
                    st.warning(f"No available choices for {field.label}.")
                    raw[field.key] = ""
                else:
                    default_index = options.index(field.default) if field.default in options else 0
                    raw[field.key] = st.selectbox(label, options, index=default_index, key=f"{calc.key}_{field.key}")
            elif field.kind == "text":
                raw[field.key] = st.text_input(label, value=field.default, key=f"{calc.key}_{field.key}")
            else:
                raw[field.key] = st.text_input(label, value=field.default, key=f"{calc.key}_{field.key}",
                                               help="Use engineering notation, for example 4.7k or 100n.")
        submitted = st.form_submit_button("Calculate", type="primary", use_container_width=True)

with right:
    st.subheader("About this calculator")
    st.write(calc.desc)
    st.info("Results include calculated values and, when provided by the calculator, formulas, working steps and graphs.")
    st.markdown("**Quick input examples**")
    st.code("4.7k  = 4,700\n100n  = 100 nanofarads\n2.2m  = 0.0022\n10u   = 10 micro-units", language="text")

if submitted:
    try:
        result = execute(calc, raw)
        st.divider()
        st.header("Calculation result")
        if result.rows:
            rows = [{"Parameter": str(label), "Result": str(value)} for label, value in result.rows]
            st.dataframe(rows, use_container_width=True, hide_index=True)
        if result.formulas:
            with st.expander("Formulas", expanded=True):
                for formula in result.formulas:
                    st.markdown(f"- `{formula}`")
        if result.steps:
            with st.expander("Calculation steps", expanded=True):
                for step in result.steps:
                    st.write(f"• {step}")
        if result.plot and result.plot.get("series"):
            st.subheader(result.plot.get("title", "Graph"))
            fig, ax = plt.subplots(figsize=(9, 4.2))
            for series in result.plot["series"]:
                x, y = series["x"], series["y"]
                kind = series.get("kind", "line")
                if kind == "point":
                    ax.plot(x, y, "o", markersize=7, label=series["label"])
                elif kind == "step":
                    ax.step(x, y, where="post", linewidth=2, label=series["label"])
                else:
                    ax.plot(x, y, linewidth=2, label=series["label"])
            if result.plot.get("logx"):
                ax.set_xscale("log")
            if result.plot.get("logy"):
                ax.set_yscale("log")
            ax.set_xlabel(result.plot.get("xlabel", ""))
            ax.set_ylabel(result.plot.get("ylabel", ""))
            ax.grid(True, alpha=.28)
            if len(result.plot["series"]) > 1 or result.plot["series"][0].get("label"):
                ax.legend()
            fig.tight_layout()
            st.pyplot(fig, use_container_width=True)
            plt.close(fig)
        st.success("Calculation completed.")
    except Exception as exc:
        st.error(f"Could not calculate: {exc}")
else:
    st.divider()
    st.info("Fill in the inputs and click **Calculate** to see your result.")

st.divider()
st.caption("ElectroCalcPro • Educational engineering tool. Verify critical designs against appropriate datasheets and engineering standards.")
