import streamlit as st
from sql_chain import RetailQA

st.set_page_config(page_title="Retail Q&A Assistant", page_icon="🛍️", layout="wide")
st.title("🛍️ Retail Q&A Assistant")
st.caption("Ask about inventory, sales and discounts in plain English.")

@st.cache_resource(show_spinner="Loading models and connecting to the database...")
def get_qa():
    return RetailQA()

qa = get_qa()

with st.sidebar:
    st.subheader("Try asking")
    samples = ["How many Nike T-Shirts are in stock?",
               "Which store sold the most units in the last 30 days?",
               "Top 5 best selling brands this year",
               "Which discounted products have fewer than 10 units left?",
               "Average price of each category"]
    for s in samples:
        if st.button(s, use_container_width=True):
            st.session_state["q"] = s
    show_sql = st.toggle("Show generated SQL", value=True)

question = st.text_input("Your question", key="q", placeholder="e.g. Which brand has the most stock?")

if st.button("Ask", type="primary") and question.strip():
    with st.spinner("Thinking..."):
        res = qa.ask(question.strip())
    if res["error"]:
        st.error(res["error"])
    else:
        st.success(res["answer"])
        if show_sql:
            st.code(res["sql"], language="sql")
        st.dataframe(res["data"], use_container_width=True)
