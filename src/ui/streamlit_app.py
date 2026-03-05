from __future__ import annotations

import json

import requests
import streamlit as st

API_BASE = st.sidebar.text_input("API Base URL", value="http://localhost:8000")
ROLE = st.sidebar.selectbox(
    "Role",
    options=[
        "service_agent",
        "senior_agent",
        "compliance_analyst",
        "supervisor",
        "platform_admin",
    ],
    index=0,
)
USER_ID = st.sidebar.text_input("User ID", value="demo-user")

HEADERS = {"x-user-id": USER_ID, "x-role": ROLE}

st.title("Governed Finance Ops Copilot")
st.caption("Retail banking operations assistant with approvals and audit trail.")

query = st.text_area("Query", value="When should enhanced due diligence be triggered?")
if st.button("Run Agent"):
    response = requests.post(
        f"{API_BASE}/v1/agent/runs",
        headers=HEADERS,
        json={"query": query},
        timeout=20,
    )
    st.subheader("Agent Response")
    st.json(response.json())

st.divider()

st.subheader("Search Policy Corpus")
search_query = st.text_input("Search query", value="retention for case notes with PII")
if st.button("Search"):
    response = requests.post(
        f"{API_BASE}/v1/retrieval/search",
        headers=HEADERS,
        json={"query": search_query, "top_k": 5, "filters": {}},
        timeout=20,
    )
    st.json(response.json())

st.divider()

if st.button("Run Eval Suite"):
    response = requests.post(
        f"{API_BASE}/v1/evals/run",
        headers=HEADERS,
        json={"eval_suite_path": "src/evals/datasets/finance_ops_eval_cases.jsonl"},
        timeout=60,
    )
    st.subheader("Eval Results")
    st.json(response.json())

st.divider()
st.subheader("Pending Approvals")
if st.button("Refresh Pending Approvals"):
    response = requests.get(f"{API_BASE}/v1/approvals/pending", headers=HEADERS, timeout=20)
    st.code(json.dumps(response.json(), indent=2))
