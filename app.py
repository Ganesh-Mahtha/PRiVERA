import streamlit as st

from src.engine import run_privera_with_policy
from src.generator import generate_answer

st.set_page_config(
    page_title="PRiVERA",
    page_icon="🛡️",
    layout="wide",
)

st.title("🛡️ PRiVERA")
st.caption("PRIVacy-preserving, Explainable Retrieval Assistant")

st.info(
    "PRiVERA retrieves relevant profile facts, filters information based on "
    "necessity, and generates answers using only the permitted context."
)

# Privacy policy controls
st.sidebar.title("Privacy Controls")
st.sidebar.caption("Configure what PRiVERA may disclose.")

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
    policies[category] = st.sidebar.selectbox(
        category.replace("_", " ").title(),
        ["Allow", "Ask first", "Block"],
        index=["Allow", "Ask first", "Block"].index(default),
        key=f"policy_{category}",
    )

approved_categories = set()

ask_first_categories = [
    category
    for category, policy in policies.items()
    if policy == "Ask first"
]

if ask_first_categories:
    st.sidebar.subheader("Approval")

    for category in ask_first_categories:
        if st.sidebar.checkbox(
            f"Approve {category.replace('_', ' ')}",
            key=f"approve_{category}",
        ):
            approved_categories.add(category)

query = st.text_input(
    "Ask a question about the demo profile",
    placeholder="What programming skills does the user have?",
)

if st.button("Run PRiVERA", type="primary"):
    if not query.strip():
        st.warning("Enter a question first.")
    else:
        with st.spinner("Retrieving, filtering and generating answer..."):
            result = run_privera_with_policy(
                query,
                policies,
                approved_categories,
            )

            answer = generate_answer(
                query,
                result["disclosed"],
            )

        st.subheader("Response")
        st.write(answer)

        col_a, col_b, col_c = st.columns(3)

        col_a.metric(
            "Retrieved candidates",
            len(result["candidates"]),
        )

        col_b.metric(
            "Selected for disclosure",
            len(result["disclosed"]),
        )

        col_c.metric(
            "Withheld",
            len(result["withheld"]),
        )

        st.divider()

        left, right = st.columns(2)

        with left:
            st.subheader("Permitted context")

            if not result["disclosed"]:
                st.write("No information selected.")

            for item in result["disclosed"]:
                with st.container(border=True):
                    st.write(item["content"])
                    st.caption(item["decision_reason"])
                    st.caption(
                        f"Policy: {item.get('policy', 'N/A')}"
                    )
                    st.caption(
                        f"Heuristic indicator: "
                        f"{item['necessity_score']:.2f}"
                    )

        with right:
            st.subheader("Withheld context")

            if not result["withheld"]:
                st.write("No retrieved items withheld.")

            for item in result["withheld"]:
                with st.container(border=True):
                    st.write(item["content"])
                    st.caption(item["decision_reason"])
                    st.caption(
                        f"Policy: {item.get('policy', 'N/A')}"
                    )
                    st.caption(
                        f"Heuristic indicator: "
                        f"{item['necessity_score']:.2f}"
                    )

        with st.expander("Inspect retrieval candidates"):
            for item in result["candidates"]:
                st.write(
                    f"{item['id']} | {item['content']} | "
                    f"TF-IDF score: "
                    f"{item['retrieval_score']:.3f}"
                )

st.divider()

st.caption(
    "Prototype using synthetic data. Filtering is heuristic and does not "
    "provide a validated privacy guarantee. Only selected facts are passed "
    "to the answer generation component."
)