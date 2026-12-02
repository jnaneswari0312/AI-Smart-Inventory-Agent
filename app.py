
import streamlit as st
from tools import analyze_inventory
from agent import run_agent

st.set_page_config(
    page_title="AI Smart Inventory Agent",
    page_icon="📦",
    layout="wide"
)

st.title("📦 AI Smart Inventory and Stock-Out Prevention Agent")
st.write("Monitor inventory, detect stock-out risks and get AI recommendations.")

if st.button("🔄 Refresh Inventory"):
    st.rerun()

df = analyze_inventory()

col1, col2, col3 = st.columns(3)

col1.metric("Total Products", len(df))
col2.metric("Stock-Out Risks", (df["Status"] == "STOCK OUT RISK").sum())
col3.metric("Low Stock Products", (df["Status"] == "LOW STOCK").sum())

st.subheader("📊 Inventory Overview")
st.dataframe(df, use_container_width=True)

st.subheader("⚠️ Inventory Alerts")

alerts = df[df["Status"] != "HEALTHY"]

if not alerts.empty:
    st.dataframe(alerts, use_container_width=True)
else:
    st.success("All products have healthy stock.")

st.subheader("🤖 Ask Your AI Inventory Agent")

question = st.text_input(
    "Ask a question",
    placeholder="Which products should I reorder first?"
)

if st.button("Get AI Recommendation"):
    if question.strip():
        with st.spinner("AI Agent is analyzing your inventory..."):
            try:
                answer = run_agent(question)
                st.write(answer)
            except Exception as e:
                st.error(f"Error: {e}")
    else:
        st.warning("Please enter a question.")
