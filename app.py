"""Streamlit UI for the Open Research Agent."""
import os
import re

import streamlit as st

from agent.core import run_research

st.set_page_config(page_title="Open Research Agent", page_icon="🔎", layout="wide")
st.title("🔎 Open Research Agent")
st.caption("Web metasearch + Wikipedia + Crossref → Gemini analysis → sourced Markdown report")


def secret_key() -> str:
    key = os.getenv("GEMINI_API_KEY", "")
    if key:
        return key
    try:
        return str(st.secrets.get("GEMINI_API_KEY", ""))
    except (FileNotFoundError, KeyError):
        return ""


with st.sidebar:
    st.header("Configuration")
    preconfigured = secret_key()
    api_key = preconfigured or st.text_input("Gemini API key", type="password",
                                           help="Keep your key out of GitHub. Put it in Streamlit secrets for deployment.")
    model = st.text_input("Gemini model ID", value="gemini-2.5-flash",
                          help="Use a model available to your API key and quota.")
    depth = st.slider("Research queries", min_value=1, max_value=6, value=3)
    per_source = st.slider("Max results per provider/query", min_value=1, max_value=8, value=4)
    st.info("Uses free public search interfaces and your Gemini API quota. Limits and access can change.")

with st.form("research"):
    topic = st.text_input("Research topic", placeholder="E.g., Battery recycling technologies in Europe")
    objective = st.text_area("Desired outcome", value="Balanced analysis with recent evidence, limitations and recommendations.")
    submitted = st.form_submit_button("Research topic", type="primary")

if submitted:
    if not api_key:
        st.error("Add GEMINI_API_KEY in secrets or paste your key into the sidebar.")
    else:
        message = st.empty()
        try:
            with st.spinner("Running research workflows..."):
                result = run_research(topic, objective, api_key, model.strip(), depth, per_source,
                                      progress=lambda value: message.caption(value))
            st.session_state["research_result"] = result
            message.empty()
        except ValueError as exc:
            st.error(str(exc))
        except Exception as exc:
            st.error(f"Research failed unexpectedly: {type(exc).__name__}. Check app logs.")

result = st.session_state.get("research_result")
if result:
    st.subheader(f"Report: {result.topic}")
    a, b, c = st.columns(3)
    a.metric("Search queries", len(result.queries))
    b.metric("Unique sources", len(result.sources))
    c.metric("Providers", len({s.provider for s in result.sources}))
    if result.warnings:
        with st.expander(f"Warnings ({len(result.warnings)})", expanded=True):
            for warning in result.warnings:
                st.warning(warning)
    tab_report, tab_sources, tab_queries = st.tabs(["Report", "Evidence inventory", "Search plan"])
    with tab_report:
        st.markdown(result.report)
        filename = re.sub(r"[^a-z0-9_-]+", "-", result.topic.lower()).strip("-")[:60] or "research"
        st.download_button("Download Markdown report", result.report,
                           file_name=f"{filename}.md", mime="text/markdown")
        st.download_button("Download research data (JSON)", result.as_json(),
                           file_name=f"{filename}.json", mime="application/json")
    with tab_sources:
        for source in result.sources:
            st.markdown(f"**[{source.id}] {source.title}** — {source.provider}")
            st.code(source.url, language=None)
            st.write(source.snippet or "No excerpt available.")
    with tab_queries:
        for index, query in enumerate(result.queries, 1):
            st.write(f"{index}. {query}")

st.divider()
st.caption("Research outputs may contain errors. Verify critical claims against original sources; snippets are not full-text verification.")
