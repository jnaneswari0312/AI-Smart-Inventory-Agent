
import os
from pathlib import Path
from typing import TypedDict

import streamlit as st
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, START, END
from tools import analyze_inventory


# Load API key from .env file (local environment)
env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path)

# Get API key from environment or Streamlit Cloud Secrets
api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    try:
        api_key = st.secrets.get("GROQ_API_KEY")
    except Exception:
        api_key = None

if not api_key:
    raise ValueError(
        "GROQ_API_KEY not found. Add it to Streamlit Cloud Secrets "
        "or your local .env file."
    )


# Initialize Groq LLM
llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.2,
    api_key=api_key
)


class AgentState(TypedDict):
    question: str
    inventory_report: str
    answer: str


def analyze_node(state):
    df = analyze_inventory()
    report = df.to_string(index=False)

    return {"inventory_report": report}


def ai_node(state):
    prompt = f"""
You are an AI Smart Inventory and Stock-Out Prevention Agent.

Inventory Report:
{state['inventory_report']}

User Question:
{state['question']}

Identify stock-out risks, explain low-stock products,
and suggest which products should be reordered.

Give simple and practical recommendations.
"""

    response = llm.invoke(prompt)

    return {"answer": response.content}


# Create LangGraph workflow
graph = StateGraph(AgentState)

graph.add_node("analyze_inventory", analyze_node)
graph.add_node("ai_analysis", ai_node)

graph.add_edge(START, "analyze_inventory")
graph.add_edge("analyze_inventory", "ai_analysis")
graph.add_edge("ai_analysis", END)

agent = graph.compile()


def run_agent(question):
    result = agent.invoke({
        "question": question,
        "inventory_report": "",
        "answer": ""
    })

    return result["answer"]
