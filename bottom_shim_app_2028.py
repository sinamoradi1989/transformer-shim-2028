
"""TO RUN: streamlit run bottom_shim_app_2028.py"""

import streamlit as st
from itertools import product

SHIM_SIZES = [0.05, 0.1, 0.12, 0.15, 0.3, 0.5]
MAX_COUNT_PER_SHIM = 2
TOLERANCE = 0.020

# ---------------- SHIM CALCULATION ----------------

def find_shims(bottom_shim, tolerance=TOLERANCE):

    best_solution = None
    best_score = None

    all_combinations = product(
        range(MAX_COUNT_PER_SHIM + 1),
        repeat=len(SHIM_SIZES)
    )

    for counts in all_combinations:

        total_shims = sum(counts)

        if total_shims == 0:
            continue

        total_thickness = sum(
            count * size
            for count, size in zip(counts, SHIM_SIZES)
        )

        error = total_thickness - bottom_shim

        if abs(error) <= tolerance + 1e-9:

            # Priority:
            # 1. Highest accuracy
            # 2. Fewest shims
            # 3. Thicker combination as tie-breaker

            score = (
                round(abs(error), 9),
                total_shims,
                -total_thickness
            )

            if best_score is None or score < best_score:
                best_score = score

                best_solution = (
                    counts,
                    total_shims,
                    total_thickness,
                    error
                )

    return best_solution


# ---------------- TCORE PROTECTION ----------------

# Initialise session state
if "tcore" not in st.session_state:
    st.session_state.tcore = 0.200

if "tcore_edit_allowed" not in st.session_state:
    st.session_state.tcore_edit_allowed = False


@st.dialog("Tcore Change Confirmation")
def confirm_tcore_change():

    st.warning(
        "Please contact the designer before changing Tcore."
    )

    st.write("Are you sure you want to change it?")

    col1, col2 = st.columns(2)

    with col1:
        if st.button("OK", use_container_width=True):
            st.session_state.tcore_edit_allowed = True
            st.rerun()

    with col2:
        if st.button("Cancel", use_container_width=True):
            st.rerun()


# ---------------- USER INTERFACE ----------------

st.title("Shim Calculator")

jig_base = st.number_input(
    "Enter jig base (mm):",
    value=4.710,
    step=0.001,
    format="%.3f"
)

bottom_ferrite_base = st.number_input(
    "Enter bottom ferrite base (mm):",
    value=3.920,
    step=0.001,
    format="%.3f"
)

# Tcore input protection
st.write("**Tcore (mm):**")

if not st.session_state.tcore_edit_allowed:

    st.number_input(
        "Tcore value",
        value=0.200,
        disabled=True,
        format="%.3f",
        label_visibility="collapsed"
    )

    if st.button("Change Tcore"):
        confirm_tcore_change()

else:

    st.number_input(
        "Tcore value",
        min_value=0.0,
        value=0.200,
        step=0.001,
        format="%.3f",
        key="tcore",
        label_visibility="collapsed"
    )

    st.caption("Tcore editing enabled.")

# ---------------- CALCULATION ----------------

bottom_shim = (
    jig_base
    - bottom_ferrite_base
    - st.session_state.tcore
)

st.write(f"**Bottom shim needed:** {bottom_shim:.3f} mm")

result = find_shims(bottom_shim)

if result is None:

    st.error("No valid combination found within ±0.020 mm")

else:

    counts, total_shims, total_thickness, error = result

    st.subheader("Selected shim combination")

    for size, count in zip(SHIM_SIZES, counts):
        if count > 0:
            st.write(f"{count} × {size:.3f} mm")

    st.write(f"**Total shims:** {total_shims}")
    st.write(f"**Total thickness:** {total_thickness:.3f} mm")
    st.write(f"**Error:** {error:+.3f} mm")

# ---------------- FOOTER ----------------

st.markdown("<br>", unsafe_allow_html=True)

st.markdown("---")

st.markdown(
    "<div style='text-align: center; color: gray;'>"
    "Created by Sina Moradi & Daniel Andrews"
    "<br>"
    "https://github.com/sinamoradi1989/transformer-shim-2028"
    "</div>",
    unsafe_allow_html=True
)
