"""Streamlit console. Native Cortex is not called. Run: streamlit run app/streamlit_app.py"""

from __future__ import annotations

from pathlib import Path

from frontier_lab import NOTICE
from frontier_lab.agent import run
from frontier_lab.generate import build_catalog
from frontier_lab.governance import Store, require_actor

try:
    import streamlit as st
except ImportError as exc:  # pragma: no cover
    raise SystemExit("install the app extra: pip install -e \".[app]\"") from exc

st.set_page_config(page_title="Frontier lab", layout="wide")
st.caption(NOTICE)
st.title("Snowflake Frontier Agent Eval Lab")
st.write("Local simulated agent. Cortex Agents, Search, Analyst, and EXECUTE_AI_EVALUATION are not-run.")

if "catalog" not in st.session_state:
    st.session_state.catalog = build_catalog()
    st.session_state.store = Store(Path("var/streamlit.db"))

token = st.selectbox("Actor", list(st.session_state.catalog.actors))
mode = st.selectbox("Mode", ["governed", "combined", "analyst_only", "search_only", "prompt_only"])
question = st.text_area("Question", "What were the leading reasons for claims denials last quarter, and which policies explain those denials?")
if st.button("Ask"):
    actor = require_actor(st.session_state.catalog, token)
    body = run(st.session_state.catalog, st.session_state.store, actor, question, mode)
    st.write(body["answer"])
    st.json({"tools": body["tools"], "result": body["result"], "cortex": body["cortex"]})
