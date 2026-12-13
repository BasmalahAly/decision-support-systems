import streamlit as st
import pandas as pd

# استيراد دوال الحسابات مباشرة من ملفات الفريق
from ahp_weights import calculate_ahp
from decision_matrix import run_decision_matrix
from TOPSIS import run_topsis

# ---------------------------------------------------------
# 1. إعداد الصفحة والتنسيق العام (Dark Mode & Clean UI)
# ---------------------------------------------------------
st.set_page_config(
    page_title="SmartDSS · Comparative Decision Support System",
    page_icon="📈",
    layout="wide"
)

st.markdown("""
<style>
    /* إخفاء الشريط العلوي الافتراضي بتاع Streamlit */
    header[data-testid="stHeader"], [data-testid="stDecoration"] {
        display: none !important;
    }

    /* خلفية الصفحة الرئيسية */
    .stApp {
        background-color: #0B1120 !important;
        color: #F8FAFC !important;
    }
    .block-container {
        padding-top: 1.4rem !important;
        padding-bottom: 2rem !important;
        max-width: 1360px;
    }

    /* توحيد ألوان النصوص والعناوين */
    h1, h2, h3, h4, p, span, label, div {
        color: #F8FAFC;
    }
    .stCaption, [data-testid="stCaptionContainer"] p {
        color: #94A3B8 !important;
    }
    .stTextInput label, .stSelectbox label, .stNumberInput label, .stRadio label {
        color: #CBD5E1 !important;
        font-weight: 600 !important;
    }

    /* تنسيق الكروت والحاويات ذات الإطار */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #111827 !important;
        border: 1px solid #1F2937 !important;
        border-radius: 14px !important;
    }

    /* خانات الإدخال والقوائم المنسدلة في الوضع الليلي */
    .stTextInput input, .stNumberInput input {
        background-color: #0F172A !important;
        color: #F8FAFC !important;
        border: 1px solid #334155 !important;
        border-radius: 8px !important;
    }
    .stTextInput input:focus, .stNumberInput input:focus {
        border-color: #6366F1 !important;
        box-shadow: 0 0 0 1px #6366F1 !important;
    }
    .stNumberInput button {
        background-color: #1E293B !important;
        color: #F8FAFC !important;
        border-color: #334155 !important;
    }
    .stNumberInput button:hover {
        background-color: #334155 !important;
    }
    div[data-baseweb="select"] > div {
        background-color: #0F172A !important;
        color: #F8FAFC !important;
        border: 1px solid #334155 !important;
        border-radius: 8px !important;
    }
    div[data-baseweb="select"] span, div[data-baseweb="select"] svg {
        color: #F8FAFC !important;
        fill: #F8FAFC !important;
    }
    ul[role="listbox"] {
        background-color: #0F172A !important;
        border: 1px solid #334155 !important;
    }
    ul[role="listbox"] li {
        color: #F8FAFC !important;
    }
    ul[role="listbox"] li:hover {
        background-color: #1E293B !important;
    }

    /* الهيدر العلوي الخاص بالتطبيق */
    .top-navbar {
        background: #111827;
        border: 1px solid #1F2937;
        border-radius: 14px;
        padding: 14px 22px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 16px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.25);
    }
    .brand-title {
        font-size: 1.2rem;
        font-weight: 800;
        color: #F8FAFC !important;
    }
    .brand-sub {
        color: #94A3B8 !important;
        font-size: 0.9rem;
        margin-left: 10px;
        padding-left: 10px;
        border-left: 1px solid #334155;
    }

    /* الشارات (Badges) */
    .badge-pill {
        background: rgba(99, 102, 241, 0.18);
        color: #A5B4FC !important;
        border: 1px solid rgba(99, 102, 241, 0.35);
        font-weight: 700;
        font-size: 0.75rem;
        padding: 4px 10px;
        border-radius: 999px;
        letter-spacing: 0.03em;
        display: inline-block;
    }
    .badge-green {
        background: rgba(16, 185, 129, 0.16);
        color: #6EE7B7 !important;
        border: 1px solid rgba(16, 185, 129, 0.35);
        font-weight: 700;
        font-size: 0.78rem;
        padding: 4px 10px;
        border-radius: 999px;
        display: inline-block;
    }
    .badge-warn {
        background: rgba(239, 68, 68, 0.16);
        color: #FCA5A5 !important;
        border: 1px solid rgba(239, 68, 68, 0.35);
        font-weight: 700;
        font-size: 0.78rem;
        padding: 4px 10px;
        border-radius: 999px;
        display: inline-block;
    }

    /* صناديق المعلومات والمعادلات وكروت الفائز */
    .info-box {
        background: #0F172A;
        border: 1px solid #1E293B;
        border-radius: 12px;
        padding: 13px 15px;
        margin-bottom: 10px;
    }
    .formula-pill {
        background: #1E1B4B;
        color: #C7D2FE !important;
        border: 1px solid #3730A3;
        font-family: monospace;
        font-size: 0.83rem;
        padding: 6px 10px;
        border-radius: 8px;
        margin-top: 6px;
        display: inline-block;
    }
    .winner-card {
        background: linear-gradient(135deg, #1E1B4B 0%, #0F172A 100%);
        border: 1.5px solid #6366F1;
        border-radius: 14px;
        padding: 16px 18px;
        margin-bottom: 12px;
        height: 100%;
    }

    /* الأزرار الأساسية (Primary - بنفسجي مضيء) */
    div.stButton > button[kind="primary"] {
        background-color: #4F46E5 !important;
        border: 1px solid #6366F1 !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        padding: 0.55rem 1rem !important;
    }
    div.stButton > button[kind="primary"] p,
    div.stButton > button[kind="primary"] span {
        color: #FFFFFF !important;
    }
    div.stButton > button[kind="primary"]:hover {
        background-color: #6366F1 !important;
        border-color: #818CF8 !important;
    }

    /* الأزرار الثانوية (Secondary - داكن بإطار أنيق) */
    div.stButton > button[kind="secondary"] {
        background-color: #1E293B !important;
        border: 1px solid #334155 !important;
        border-radius: 10px !important;
        font-weight: 500 !important;
    }
    div.stButton > button[kind="secondary"] p,
    div.stButton > button[kind="secondary"] span {
        color: #E2E8F0 !important;
    }
    div.stButton > button[kind="secondary"]:hover {
        background-color: #283548 !important;
        border-color: #6366F1 !important;
    }
    div.stButton > button[kind="secondary"]:hover p {
        color: #FFFFFF !important;
    }

    /* تنسيق الـ Expander */
    details {
        background-color: #0F172A !important;
        border: 1px solid #1E293B !important;
        border-radius: 10px !important;
    }
    summary {
        color: #E2E8F0 !important;
    }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# 2. تهيئة الحالة الديناميكية (Session State - بدون أي داتا ثابتة)
# ---------------------------------------------------------
if "step" not in st.session_state:
    st.session_state.step = 1
if "alternatives" not in st.session_state:
    st.session_state.alternatives = [
        "DeltaPack Supplies", "NileFlex Packaging", "PrimeWrap Egypt", "GreenCarton Works"
    ]
if "user_criteria" not in st.session_state:
    st.session_state.user_criteria = [
        {"name": "Cost", "direction": "Cost (Lower is better)"},
        {"name": "Quality", "direction": "Benefit (Higher is better)"},
        {"name": "Delivery_Time", "direction": "Cost (Lower is better)"},
        {"name": "Reliability", "direction": "Benefit (Higher is better)"},
    ]

# ---------------------------------------------------------
# 3. الهيدر العلوي (Top Navigation Bar)
# ---------------------------------------------------------
st.markdown("""
<div class="top-navbar">
    <div>
        <span class="brand-title">📈 SmartDSS</span>
        <span class="brand-sub">Dynamic Decision Support System</span>
    </div>
    <div>
        <span class="badge-pill">1. Alternatives → 2. Criteria → 3. AHP → 4. Data Input → 5. DM vs TOPSIS</span>
    </div>
</div>
""", unsafe_allow_html=True)

st.markdown("<span class='badge-pill'>DECISION WORKSPACE</span> &nbsp; <span style='color:#94A3B8; font-size:0.85rem;'>/ NILEBITE FOODS · DUAL-METHOD ENGINE</span>", unsafe_allow_html=True)
st.title("Decision Support System")
st.caption("Define alternatives and criteria manually, derive mandatory AHP weights, enter evaluation data, and compare Weighted Decision Matrix vs TOPSIS visually.")

# ---------------------------------------------------------
# 4. شريط المراحل الخمسة التفاعلي (5-Step Interactive Stepper)
# ---------------------------------------------------------
with st.container(border=True):
    step_cols = st.columns(5)
    steps_info = [
        (1, "Alternatives", "Count & names"),
        (2, "Criteria", "Benefit or Cost"),
        (3, "AHP Weights", "Mandatory check"),
        (4, "Data Input", "Evaluation matrix"),
        (5, "Comparison", "DM vs TOPSIS charts"),
    ]
    for col, (num, title, sub) in zip(step_cols, steps_info):
        with col:
            is_active = (st.session_state.step == num)
            is_done = (st.session_state.step > num)
            prefix = "✅" if is_done else f"0{num}"
            btn_type = "primary" if is_active else "secondary"
            if st.button(
                f"{prefix}  {title}\n{sub}", key=f"step_nav_{num}",
                use_container_width=True, type=btn_type
            ):
                st.session_state.step = num
                st.rerun()

# ---------------------------------------------------------
# 5. تجهيز البيانات الديناميكية المشتركة بين الخطوات
# ---------------------------------------------------------
display_alts = [
    {"id": f"A{i+1}", "name": name.strip() if name.strip() else f"Alternative {i+1}"}
    for i, name in enumerate(st.session_state.alternatives)
]

active_criteria = []
for idx, c in enumerate(st.session_state.user_criteria):
    clean_label = c["name"].strip() if c["name"].strip() else f"Criterion {idx+1}"
    is_cost = c["direction"].startswith("Cost")
    active_criteria.append({
        "key": f"C{idx+1}_{clean_label}",
        "label": clean_label,
        "lower_is_better": is_cost,
        "direction": "C" if is_cost else "B",
    })

n_c = len(active_criteria)
criteria_signature = tuple(c["label"] for c in active_criteria)
if st.session_state.get("ahp_input_criteria_signature") != criteria_signature:
    # Judgments belong to a specific ordered criteria set. Clear them if names/order/count changes.
    for state_key in list(st.session_state):
        if state_key.startswith(("ahp_judgment_who_v3_", "ahp_judgment_mag_v3_", "ahp_who_v3_", "ahp_mag_v3_")):
            del st.session_state[state_key]
    st.session_state.ahp_input_criteria_signature = criteria_signature

pair_inputs = {}
all_pairs = [(i, j) for i in range(n_c) for j in range(i + 1, n_c)]
for i, j in all_pairs:
    who = st.session_state.get(f"ahp_judgment_who_v3_{i}_{j}")
    magnitude = st.session_state.get(f"ahp_judgment_mag_v3_{i}_{j}")
    if who in (1, 2) and magnitude in (1, 3, 5, 7, 9):
        pair_inputs[(i, j)] = (who, magnitude)

ahp_complete = len(pair_inputs) == len(all_pairs)
ahp_result = calculate_ahp(pair_inputs, [c["label"] for c in active_criteria]) if ahp_complete else None
ahp_weights = ahp_result["weights"] if ahp_result else None
if st.session_state.step in (4, 5) and (ahp_result is None or not ahp_result["is_consistent"]):
    st.session_state.step = 3
    st.warning("Complete all AHP comparisons and reach CR < 0.10 before evaluating suppliers.")

# ---------------------------------------------------------
# 6. محتوى كل خطوة من الخطوات الخمسة
# ---------------------------------------------------------

# ==================== STEP 1: NUMBER OF ALTERNATIVES & MANUAL ENTRY ====================
if st.session_state.step == 1:
    with st.container(border=True):
        st.markdown("<span class='badge-pill'>STEP 01 / 05</span>", unsafe_allow_html=True)
        st.subheader("1️⃣ Define Number of Alternatives & Add Them Manually")
        st.caption("Specify how many alternatives you are comparing, then type each alternative's name manually.")

        c_num, _ = st.columns([1.2, 2.8])
        with c_num:
            num_alts = st.number_input(
                "How many alternatives do you want to evaluate?",
                min_value=2,
                max_value=10,
                value=len(st.session_state.alternatives),
                step=1,
                key="num_alts_input"
            )

        if num_alts > len(st.session_state.alternatives):
            st.session_state.alternatives.extend([""] * (num_alts - len(st.session_state.alternatives)))
            st.rerun()
        elif num_alts < len(st.session_state.alternatives):
            st.session_state.alternatives = st.session_state.alternatives[:num_alts]
            st.rerun()

        st.markdown("---")
        st.markdown("**Enter Alternative Names Manually:**")
        alt_cols = st.columns(2)
        for i in range(num_alts):
            with alt_cols[i % 2]:
                st.session_state.alternatives[i] = st.text_input(
                    f"Alternative #{i+1} Name",
                    value=st.session_state.alternatives[i],
                    key=f"manual_alt_{i}",
                    placeholder=f"e.g., Supplier {i+1} / Option {chr(65+i)}..."
                )

        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("Next: Step 2 — Add Criteria →", type="primary"):
            st.session_state.step = 2
            st.rerun()

# ==================== STEP 2: ADD CRITERIA MANUALLY & BENEFIT/COST ====================
elif st.session_state.step == 2:
    with st.container(border=True):
        st.markdown("<span class='badge-pill'>STEP 02 / 05</span>", unsafe_allow_html=True)
        st.subheader("2️⃣ Add Criteria Manually & Set Evaluation Type (Benefit or Cost)")
        st.caption("Enter each evaluation criterion and choose whether higher values are better (Benefit) or lower values are better (Cost).")

        c_num, _ = st.columns([1.2, 2.8])
        with c_num:
            num_crits = st.number_input(
                "Number of Evaluation Criteria",
                min_value=2,
                max_value=8,
                value=len(st.session_state.user_criteria),
                step=1,
                key="num_crits_input"
            )

        if num_crits > len(st.session_state.user_criteria):
            for _ in range(num_crits - len(st.session_state.user_criteria)):
                st.session_state.user_criteria.append({"name": "", "direction": "Benefit (Higher is better)"})
            st.rerun()
        elif num_crits < len(st.session_state.user_criteria):
            st.session_state.user_criteria = st.session_state.user_criteria[:num_crits]
            st.rerun()

        st.markdown("---")
        for idx in range(num_crits):
            col1, col2 = st.columns([2.2, 1.8])
            with col1:
                st.session_state.user_criteria[idx]["name"] = st.text_input(
                    f"Criterion #{idx+1} Name",
                    value=st.session_state.user_criteria[idx]["name"],
                    key=f"crit_name_input_{idx}",
                    placeholder=f"e.g., Cost, Quality, Delivery Time..."
                )
            with col2:
                st.session_state.user_criteria[idx]["direction"] = st.selectbox(
                    f"Criterion #{idx+1} Evaluation Type",
                    ["Cost (Lower is better)", "Benefit (Higher is better)"],
                    index=0 if st.session_state.user_criteria[idx]["direction"].startswith("Cost") else 1,
                    key=f"crit_dir_input_{idx}"
                )

        st.markdown("<br>", unsafe_allow_html=True)
        b1, b2, _ = st.columns([1.2, 1.8, 3])
        with b1:
            if st.button("← Back to Step 1", use_container_width=True):
                st.session_state.step = 1
                st.rerun()
        with b2:
            if st.button("Next: Step 3 — AHP Comparison →", type="primary", use_container_width=True):
                st.session_state.step = 3
                st.rerun()

# ==================== STEP 3: MANDATORY AHP PAIRWISE COMPARISON ====================
elif st.session_state.step == 3:
    left_ahp, right_ahp = st.columns([1.25, 1], gap="large")

    with left_ahp:
        with st.container(border=True):
            st.markdown("<span class='badge-pill'>STEP 03 / 05 · MANDATORY</span>", unsafe_allow_html=True)
            st.subheader("3️⃣ AHP Pairwise Comparison (ahp_weights.py)")
            st.caption("For every pair, choose the more important criterion and an integer intensity: 1, 3, 5, 7, or 9. Weights are calculated from these judgments; no weight defaults are used.")

            pairs = [(i, j) for i in range(n_c) for j in range(i + 1, n_c)]
            for i, j in pairs:
                c1_lbl = active_criteria[i]["label"]
                c2_lbl = active_criteria[j]["label"]
                pc1, pc2, pc3 = st.columns([1.8, 2.2, 1.3])
                with pc1:
                    st.markdown(f"<div style='padding-top:8px; font-weight:600; color:#E2E8F0;'>{c1_lbl} vs {c2_lbl}</div>", unsafe_allow_html=True)

                who_key = f"ahp_who_v3_{i}_{j}"
                who_saved_key = f"ahp_judgment_who_v3_{i}_{j}"
                who_options = ["Choose criterion", f"1 · {c1_lbl}", f"2 · {c2_lbl}"]
                saved_who = st.session_state.get(who_saved_key)
                initial_who = f"{saved_who} · {c1_lbl if saved_who == 1 else c2_lbl}" if saved_who in (1, 2) else who_options[0]
                if who_key not in st.session_state:
                    st.session_state[who_key] = initial_who
                with pc2:
                    choice = st.selectbox(
                        f"More important ({i},{j})",
                        who_options,
                        key=who_key,
                        label_visibility="collapsed"
                    )
                who = 1 if choice.startswith("1 ·") else 2 if choice.startswith("2 ·") else None
                st.session_state[who_saved_key] = who

                mag_key = f"ahp_mag_v3_{i}_{j}"
                mag_saved_key = f"ahp_judgment_mag_v3_{i}_{j}"
                mag_options = ["Choose intensity", "1", "3", "5", "7", "9"]
                saved_mag = st.session_state.get(mag_saved_key)
                initial_mag = str(saved_mag) if saved_mag in (1, 3, 5, 7, 9) else mag_options[0]
                if mag_key not in st.session_state:
                    st.session_state[mag_key] = initial_mag
                with pc3:
                    magnitude_text = st.selectbox(
                        f"Intensity ({i},{j})",
                        mag_options,
                        key=mag_key,
                        label_visibility="collapsed"
                    )
                magnitude = int(magnitude_text) if magnitude_text in {"1", "3", "5", "7", "9"} else None
                st.session_state[mag_saved_key] = magnitude
                if who is not None and magnitude is not None:
                    pair_inputs[(i, j)] = (who, magnitude)

            ahp_complete = len(pair_inputs) == len(pairs)
            ahp_result = calculate_ahp(pair_inputs, [c["label"] for c in active_criteria]) if ahp_complete else None
            ahp_weights = ahp_result["weights"] if ahp_result else None

    with right_ahp:
        with st.container(border=True):
            st.markdown("<span class='badge-pill'>AHP LIVE OUTPUT</span>", unsafe_allow_html=True)
            st.subheader("Derived Criteria Weights & Consistency")

            if ahp_result is None:
                st.info("Complete every pairwise comparison to derive AHP weights. No default weights are used.")
            else:
                cr_val = ahp_result["CR"]
                if ahp_result["is_consistent"]:
                    st.markdown(f"<span class='badge-green'>✓ Consistent Judgments: CR = {cr_val:.4f} (< 0.10)</span>", unsafe_allow_html=True)
                else:
                    st.markdown(f"<span class='badge-warn'>⚠ Inconsistent Judgments: CR = {cr_val:.4f} (≥ 0.10)</span>", unsafe_allow_html=True)

                weights_df = pd.DataFrame({
                    "Criterion": [c["label"] for c in active_criteria],
                    "Type": ["Cost (↓)" if c["lower_is_better"] else "Benefit (↑)" for c in active_criteria],
                    "AHP Weight": [round(w, 4) for w in ahp_weights],
                    "Weight (%)": [f"{w*100:.1f}%" for w in ahp_weights],
                })
                st.dataframe(weights_df, use_container_width=True, hide_index=True)

                st.markdown(f"""
                <div class="info-box">
                    <strong>Consistency Metrics (ahp_weights.py)</strong><br>
                    <div class="formula-pill">
                        λ_max = {ahp_result['lambda_max']:.4f} &nbsp;|&nbsp; CI = {ahp_result['CI']:.4f} &nbsp;|&nbsp; CR = {cr_val:.4f}
                    </div>
                </div>
                """, unsafe_allow_html=True)

                with st.expander("View AHP Pairwise Matrix"):
                    pair_df = pd.DataFrame(
                        [[round(val, 3) for val in row] for row in ahp_result["matrix"]],
                        index=[c["label"] for c in active_criteria],
                        columns=[c["label"] for c in active_criteria],
                    )
                    st.dataframe(pair_df, use_container_width=True)

    st.markdown("<br>", unsafe_allow_html=True)
    b1, b2, _ = st.columns([1.2, 2.2, 3])
    with b1:
        if st.button("← Back to Step 2", use_container_width=True):
            st.session_state.step = 2
            st.rerun()
    with b2:
        if st.button(
            "Next: Step 4 — Enter Evaluation Matrix →", type="primary", use_container_width=True,
            disabled=(ahp_result is None or not ahp_result["is_consistent"])
        ):
            st.session_state.step = 4
            st.rerun()

# ==================== STEP 4: ENTER MATRIX VALUES ONLY (CALCULATES BOTH) ====================
elif st.session_state.step == 4:
    with st.container(border=True):
        st.markdown("<span class='badge-pill'>STEP 04 / 05</span>", unsafe_allow_html=True)
        st.subheader("4️⃣ Enter Alternative Evaluation Matrix")
        st.caption("Enter the numeric values for each alternative. Both Weighted Decision Matrix and TOPSIS will automatically calculate results using the derived AHP weights.")

        w_summary = " · ".join([f"{active_criteria[k]['label']}: {ahp_weights[k]*100:.1f}%" for k in range(n_c)])
        st.markdown(f"""
        <div class="info-box">
            <strong>Active AHP Weights Passing to Both Models (decision_matrix.py & TOPSIS.py):</strong><br>
            <span style="color:#A5B4FC; font-weight:600;">{w_summary}</span>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("---")
        mh1, mh2 = st.columns([3, 1])
        with mh1:
            st.markdown("**📊 Alternative Evaluation Matrix** *(Enter numeric scores/values)*")
        with mh2:
            if st.button("🔄 Reset Matrix", use_container_width=True):
                for j in range(n_c):
                    for i in range(len(display_alts)):
                        st.session_state[f"mat_{j}_{i}"] = 0.0
                st.rerun()

        header_cols = st.columns([2.2] + [1.2] * len(display_alts))
        header_cols[0].markdown("**Criterion**")
        for i, alt in enumerate(display_alts):
            header_cols[i + 1].markdown(f"**{alt['name']}**")

        for j, crit in enumerate(active_criteria):
            row_cols = st.columns([2.2] + [1.2] * len(display_alts))
            dir_tag = "↓ Cost" if crit["lower_is_better"] else "↑ Benefit"
            row_cols[0].markdown(
                f"**{crit['label']}** <span style='color:#94A3B8;font-size:0.78rem;'>({dir_tag})</span>",
                unsafe_allow_html=True
            )
            for i in range(len(display_alts)):
                row_cols[i + 1].number_input(
                    f"cell_{j}_{i}",
                    min_value=0.0,
                    value=float(st.session_state.get(f"mat_{j}_{i}", 0.0)),
                    step=1.0,
                    key=f"mat_{j}_{i}",
                    label_visibility="collapsed"
                )

        st.markdown("<br>", unsafe_allow_html=True)
        b1, b2, _ = st.columns([1.2, 2.5, 2.6])
        with b1:
            if st.button("← Back to Step 3", use_container_width=True):
                st.session_state.step = 3
                st.rerun()
        with b2:
            if st.button("Next: Step 5 — Calculate Both & Compare →", type="primary", use_container_width=True):
                st.session_state.step = 5
                st.rerun()

# ==================== STEP 5: COMPARATIVE RESULTS & VISUALIZATIONS (BOTH METHODS) ====================
else:
    dynamic_records = []
    has_data = False
    for i, alt in enumerate(display_alts):
        rec = {"Supplier_ID": alt["id"], "Supplier_Name": alt["name"]}
        for j, crit in enumerate(active_criteria):
            val = float(st.session_state.get(f"mat_{j}_{i}", 0.0))
            if val > 0:
                has_data = True
            rec[crit["key"]] = val
        dynamic_records.append(rec)

    with st.container(border=True):
        st.markdown("<span class='badge-pill'>STEP 05 / 05 · COMPARATIVE RESULTS & VISUALIZATIONS</span>", unsafe_allow_html=True)
        st.subheader("5️⃣ Method Comparison: Weighted Decision Matrix vs TOPSIS")
        st.caption("Side-by-side evaluation of all alternatives using both integrated Python models with the derived AHP weights.")

        if not has_data:
            st.warning("No numeric values entered yet. Go back to **Step 4** to fill the evaluation matrix.")
            if st.button("← Go to Step 4 to Enter Data", type="primary"):
                st.session_state.step = 4
                st.rerun()
        else:
            directions_dict = {c["key"]: c["direction"] for c in active_criteria}
            cols_dict = {c["key"]: c["key"] for c in active_criteria}

            # تشغيل الطريقتين معاً على نفس المدخلات وأوزان AHP
            dm_res = run_decision_matrix(dynamic_records, ahp_weights, criteria_specs=active_criteria)
            tp_res = run_topsis(dynamic_records, ahp_weights, directions_dict, criteria_columns=cols_dict)

            dm_by_id = {item["id"]: item for item in dm_res["ranking"]}
            tp_by_id = {item["id"]: item for item in tp_res["ranking"]}
            dm_ranks = {item["id"]: idx + 1 for idx, item in enumerate(dm_res["ranking"])}
            tp_ranks = {item["id"]: idx + 1 for idx, item in enumerate(tp_res["ranking"])}

            best_dm = dm_res["ranking"][0]
            best_tp = tp_res["ranking"][0]

            # --- بطاقات الفائز في كل طريقة ---
            w_col1, w_col2 = st.columns(2, gap="large")
            with w_col1:
                st.markdown(f"""
                <div class="winner-card">
                    <span class="badge-pill">🏆 WINNER · WEIGHTED DECISION MATRIX</span>
                    <h3 style="margin:8px 0 4px 0; color:#F8FAFC;">
                        #1 {best_dm['name']} ({best_dm['score']*100:.1f}%)
                    </h3>
                    <p style="margin:0; color:#CBD5E1; font-size:0.86rem;">
                        Exact Score: <strong>{best_dm['score']:.4f}</strong> · Computed via <code>decision_matrix.py</code>
                    </p>
                </div>
                """, unsafe_allow_html=True)

            with w_col2:
                st.markdown(f"""
                <div class="winner-card">
                    <span class="badge-pill">🏆 WINNER · TOPSIS</span>
                    <h3 style="margin:8px 0 4px 0; color:#F8FAFC;">
                        #1 {best_tp['name']} ({best_tp['score']*100:.1f}%)
                    </h3>
                    <p style="margin:0; color:#CBD5E1; font-size:0.86rem;">
                        Closeness: <strong>{best_tp['score']:.4f}</strong> (S⁺={best_tp['S_plus']:.4f}, S⁻={best_tp['S_minus']:.4f}) · <code>TOPSIS.py</code>
                    </p>
                </div>
                """, unsafe_allow_html=True)

            # --- تحليل الاتفاق أو الاختلاف بين الطريقتين ---
            if best_dm["id"] == best_tp["id"]:
                st.success(
                    f"**Model Agreement:** Both **Weighted Decision Matrix** and **TOPSIS** recommend **{best_dm['name']}** as the #1 choice, "
                    f"confirming a robust decision across both linear normalization and ideal-distance methods."
                )
            else:
                st.warning(
                    f"**Model Divergence:** **Weighted Decision Matrix** ranks **{best_dm['name']}** #1 ({best_dm['score']:.4f}), "
                    f"whereas **TOPSIS** ranks **{best_tp['name']}** #1 ({best_tp['score']:.4f}). "
                    f"This happens because Decision Matrix uses linear min-max scaling, while TOPSIS penalizes alternatives that are far from the ideal profile (A⁺) on high-weight criteria."
                )

            # --- جدول المقارنة الشامل ---
            comp_rows = []
            for alt in display_alts:
                aid = alt["id"]
                dm_s = dm_by_id[aid]["score"]
                tp_s = tp_by_id[aid]["score"]
                avg_pct = ((dm_s + tp_s) / 2.0) * 100.0
                comp_rows.append({
                    "Alternative": alt["name"],
                    "DM Score": round(dm_s, 4),
                    "DM (%)": round(dm_s * 100, 1),
                    "DM Rank": f"#{dm_ranks[aid]}",
                    "TOPSIS Score": round(tp_s, 4),
                    "TOPSIS (%)": round(tp_s * 100, 1),
                    "TOPSIS Rank": f"#{tp_ranks[aid]}",
                    "S+": round(tp_by_id[aid]["S_plus"], 4),
                    "S-": round(tp_by_id[aid]["S_minus"], 4),
                    "Combined Avg (%)": round(avg_pct, 1),
                })

            comp_df = pd.DataFrame(comp_rows)
            st.markdown("### 📋 Comparative Ranking Table")
            st.caption("Rows follow the input alternative order. Compare DM Rank and TOPSIS Rank separately; Combined Avg is a summary only.")
            st.dataframe(comp_df, use_container_width=True, hide_index=True)

            # --- الرسوم البيانية المقارنة (Visualizations & Charts) ---
            st.markdown("---")
            st.markdown("### 📊 Comparative Visualizations")

            # Chart 1: المقارنة الرئيسية جنباً إلى جنب بين الطريقتين
            st.markdown("**1. Side-by-Side Method Comparison: Weighted Decision Matrix (%) vs TOPSIS (%)**")
            method_comp_chart = pd.DataFrame({
                "Alternative": [r["Alternative"] for r in comp_rows],
                "Weighted Decision Matrix (%)": [r["DM (%)"] for r in comp_rows],
                "TOPSIS Closeness (%)": [r["TOPSIS (%)"] for r in comp_rows],
            }).set_index("Alternative")
            st.bar_chart(method_comp_chart)

            ch_left, ch_right = st.columns(2, gap="large")
            with ch_left:
                st.markdown("**2. TOPSIS Ideal Distances: S⁺ (to Best) vs S⁻ (to Worst)**")
                dist_chart = pd.DataFrame({
                    "Alternative": [r["Alternative"] for r in comp_rows],
                    "S+ (Lower is better)": [r["S+"] for r in comp_rows],
                    "S- (Higher is better)": [r["S-"] for r in comp_rows],
                }).set_index("Alternative")
                st.bar_chart(dist_chart)

            with ch_right:
                st.markdown("**3. Decision Matrix Weighted Contribution by Criterion (%)**")
                contrib_rows = []
                for alt in display_alts:
                    aid = alt["id"]
                    row_d = {"Alternative": alt["name"]}
                    for c in active_criteria:
                        row_d[c["label"]] = round(dm_by_id[aid]["contributions"][c["key"]] * 100, 1)
                    contrib_rows.append(row_d)
                contrib_df = pd.DataFrame(contrib_rows).set_index("Alternative")
                st.bar_chart(contrib_df)

            # قسم اختياري لعرض خطوات المعادلات للدكتور أثناء المناقشة
            with st.expander("ƒ View Step-by-Step Mathematical Formulas & Intermediate Values"):
                st.markdown(f"**AHP Consistency Check:** `λ_max = {ahp_result['lambda_max']:.4f}` | `CI = {ahp_result['CI']:.4f}` | `CR = {ahp_result['CR']:.4f}`")
                st.markdown("**TOPSIS Ideal Best (A⁺):** `" + str([round(x, 4) for x in tp_res["A_plus"]]) + "`")
                st.markdown("**TOPSIS Ideal Worst (A⁻):** `" + str([round(x, 4) for x in tp_res["A_minus"]]) + "`")

    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("← Back to Step 4 (Modify Input Matrix)"):
        st.session_state.step = 4
        st.rerun()