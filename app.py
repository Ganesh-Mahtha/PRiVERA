import streamlit as st

from src.engine import run_privera_with_policy
from src.generator import generate_answer

st.set_page_config(
    page_title="PRiVERA | Privacy-aware Retrieval",
    page_icon="🛡️",
    layout="wide",
)

# -------------------- STYLING --------------------

st.markdown("""
<style>
    .stApp {
        background: #0B1120;
        color: #E5E7EB;
    }

    [data-testid="stSidebar"] {
        background: #111827;
        border-right: 1px solid #263244;
    }

    [data-testid="stSidebar"] * {
        color: #E5E7EB !important;
    }

    .block-container {
        max-width: 1200px;
        padding-top: 2.5rem;
        padding-bottom: 3rem;
    }

    .hero-label {
        color: #34D399;
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 2px;
        text-transform: uppercase;
    }

    .hero-title {
        font-size: 2.7rem;
        font-weight: 800;
        color: #F9FAFB;
        letter-spacing: -1.5px;
        margin-bottom: 0;
    }

    .hero-subtitle {
        color: #9CA3AF;
        font-size: 1rem;
        margin-top: 0.3rem;
        margin-bottom: 1.8rem;
    }

    .status-card {
        background: linear-gradient(135deg, #102A25, #132338);
        border: 1px solid #245447;
        border-radius: 14px;
        padding: 18px 22px;
        margin-bottom: 1.8rem;
    }

    .status-title {
        color: #6EE7B7;
        font-weight: 700;
        margin-bottom: 4px;
    }

    .status-text {
        color: #C1D5CF;
        font-size: 0.92rem;
    }

    .section-title {
        color: #F9FAFB;
        font-size: 1.35rem;
        font-weight: 700;
        margin-bottom: 0.3rem;
    }

    .muted {
        color: #9CA3AF;
        font-size: 0.9rem;
    }

    .result-card {
        background: #111827;
        border: 1px solid #263244;
        border-radius: 14px;
        padding: 20px;
        margin-bottom: 12px;
    }

    .answer-card {
        background: #122820;
        border: 1px solid #28644F;
        border-radius: 16px;
        padding: 24px;
        margin: 1rem 0 1.5rem 0;
    }

    .answer-label {
        color: #6EE7B7;
        font-size: 0.75rem;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        font-weight: 700;
        margin-bottom: 10px;
    }

    .answer-text {
        color: #F3F4F6;
        font-size: 1.1rem;
        line-height: 1.7;
    }

    div[data-testid="stMetric"] {
        background: #111827;
        border: 1px solid #263244;
        border-radius: 12px;
        padding: 16px;
    }

    div[data-testid="stMetricLabel"] {
        color: #9CA3AF;
    }

    div[data-testid="stMetricValue"] {
        color: #F9FAFB;
    }

    div.stButton > button[kind="primary"] {
        background: #10B981;
        border: none;
        color: #06140F;
        border-radius: 10px;
        font-weight: 700;
        padding: 0.65rem 1.3rem;
    }

    div.stButton > button[kind="primary"]:hover {
        background: #34D399;
        color: #06140F;
    }

    div[data-testid="stTextInput"] input {
        background: #111827;
        color: #F9FAFB;
        border: 1px solid #374151;
        border-radius: 10px;
    }

    div[data-testid="stSelectbox"] div[data-baseweb="select"] {
        background: #1F2937;
        border-radius: 8px;
    }

    hr {
        border-color: #263244;
    }

    .footer-note {
        color: #6B7280;
        font-size: 0.78rem;
        line-height: 1.6;
    }
</style>
""", unsafe_allow_html=True)


# -------------------- SIDEBAR --------------------

with st.sidebar:

    st.markdown("## 🛡️ PRiVERA")
    st.caption("Privacy configuration")

    st.divider()

    st.markdown("### Privacy policies")
    st.caption("Control which categories may be disclosed.")

    categories = {
        "skills": "Allow",
        "projects": "Allow",
        "experience": "Allow",
        "education": "Allow",
        "academic_performance": "Ask first",
        "contact": "Block",
        "location": "Ask first",
        "certifications": "Allow",
    }

    policies = {}

    for category, default in categories.items():

        policies[category] = st.selectbox(
            category.replace("_", " ").title(),
            ["Allow", "Ask first", "Block"],
            index=["Allow", "Ask first", "Block"].index(default),
            key=f"policy_{category}",
        )

    ask_first_categories = [
        category
        for category, policy in policies.items()
        if policy == "Ask first"
    ]

    approved_categories = set()

    if ask_first_categories:

        st.divider()
        st.markdown("### User approvals")
        st.caption("Explicitly approve information before disclosure.")

        for category in ask_first_categories:

            if st.checkbox(
                f"Approve {category.replace('_', ' ')}",
                key=f"approve_{category}",
            ):
                approved_categories.add(category)

    st.divider()

    st.caption(
        "Your policy configuration is applied before "
        "the answer generation step."
    )


# -------------------- HEADER --------------------

st.markdown(
    '<div class="hero-label">Privacy-aware retrieval system</div>',
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="hero-title">PRiVERA</div>',
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="hero-subtitle">'
    'Answer the question, not the whole profile.'
    '</div>',
    unsafe_allow_html=True,
)

st.markdown("""
<div class="status-card">
    <div class="status-title">● Privacy filtering enabled</div>
    <div class="status-text">
        Retrieve relevant facts, evaluate necessity and policy,
        and generate answers using permitted context only.
    </div>
</div>
""", unsafe_allow_html=True)


# -------------------- QUERY --------------------

st.markdown("### Ask your profile")
st.caption(
    "Ask a question about the fictional demo profile. "
    "Disclosure is evaluated before answer generation."
)

query = st.text_input(
    "Query",
    placeholder="e.g. What programming skills does the user have?",
    label_visibility="collapsed",
)

run_button = st.button(
    "🔎 Run privacy-aware query",
    type="primary",
)


# -------------------- PROCESS --------------------

if run_button:

    if not query.strip():

        st.warning("Please enter a question.")

    else:

        with st.spinner("Evaluating privacy policies and generating response..."):

            result = run_privera_with_policy(
                query,
                policies,
                approved_categories,
            )

            answer = generate_answer(
                query,
                result["disclosed"],
            )


        # -------------------- ANSWER --------------------

        st.markdown("---")

        st.markdown("### Response")

        st.markdown(
            f"""
            <div class="answer-card">
                <div class="answer-label">Generated answer</div>
                <div class="answer-text">{answer}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


        # -------------------- METRICS --------------------

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Retrieved",
            len(result["candidates"]),
        )

        col2.metric(
            "Permitted",
            len(result["disclosed"]),
        )

        col3.metric(
            "Withheld",
            len(result["withheld"]),
        )


        st.markdown("---")


        # -------------------- CONTEXT --------------------

        left, right = st.columns(2, gap="large")

        with left:

            st.markdown("### 🟢 Permitted context")

            st.caption(
                "Information selected for answer generation."
            )

            if not result["disclosed"]:

                st.info("No information was permitted.")

            for item in result["disclosed"]:

                with st.container(border=True):

                    st.write(item["content"])

                    st.caption(item["decision_reason"])

                    st.caption(
                        f"Policy: {item.get('policy', 'N/A')}"
                    )

                    st.caption(
                        f"Indicator: {item['necessity_score']:.2f}"
                    )


        with right:

            st.markdown("### 🔴 Withheld context")

            st.caption(
                "Retrieved information that was not disclosed."
            )

            if not result["withheld"]:

                st.success("No information was withheld.")

            for item in result["withheld"]:

                with st.container(border=True):

                    st.write(item["content"])

                    st.caption(item["decision_reason"])

                    st.caption(
                        f"Policy: {item.get('policy', 'N/A')}"
                    )

                    st.caption(
                        f"Indicator: {item['necessity_score']:.2f}"
                    )


        # -------------------- RETRIEVAL INSPECTOR --------------------

        with st.expander("View retrieval inspection"):

            for item in result["candidates"]:

                st.markdown(
                    f"**{item['id']}** · "
                    f"TF-IDF score: "
                    f"`{item['retrieval_score']:.3f}`"
                )

                st.write(item["content"])

                st.divider()


# -------------------- FOOTER --------------------

st.markdown("---")

st.markdown(
    """
    <div class="footer-note">
    PRiVERA research prototype · Synthetic profile data ·
    Filtering is heuristic and does not constitute a validated privacy
    guarantee. Only selected facts are passed to the answer generation
    component.
    </div>
    """,
    unsafe_allow_html=True,
)