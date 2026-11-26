
import streamlit as st

from src.engine import run_privera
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

query = st.text_input(
    "Ask a question about the demo profile",
    placeholder="What programming skills does the user have?",
)

if st.button("Run PRiVERA", type="primary"):
    if not query.strip():
        st.warning("Enter a question first.")
    else:
        with st.spinner("Retrieving, filtering and generating answer..."):
            result = run_privera(query)
            answer = generate_answer(query, result["disclosed"])

        st.subheader("Response")
        st.write(answer)

        col_a, col_b, col_c = st.columns(3)
        col_a.metric("Retrieved candidates", len(result["candidates"]))
        col_b.metric("Selected for disclosure", len(result["disclosed"]))
        col_c.metric("Withheld", len(result["withheld"]))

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
                        f"Heuristic indicator: "
                        f"{item['necessity_score']:.2f}"
                    )

        with st.expander("Inspect retrieval candidates"):
            for item in result["candidates"]:
                st.write(
                    f"{item['id']} | {item['content']} | "
                    f"TF-IDF score: {item['retrieval_score']:.3f}"
                )

st.divider()

st.caption(
    "Prototype using synthetic data. Filtering is heuristic and does not "
    "provide a validated privacy guarantee. Only selected facts are passed "
    "to the answer generation component."
)

