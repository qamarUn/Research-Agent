# Open Research Agent

A small, deployable **agentic research assistant** built with Python, Streamlit, and Google's Gemini API. It plans targeted searches, searches multiple independent providers (DDGS web metasearch, Wikipedia, Crossref), deduplicates results, and synthesizes a Markdown report with traceable source IDs. Reports and source inventories can be downloaded as Markdown and JSON.

## Requirements

- Python **3.12** recommended
- A Google AI Studio Gemini API key (subject to Google's current free-tier eligibility, quotas, and regional availability)
- Internet access for search endpoints

## Run locally

```bash
python -m venv .venv
# Linux / macOS:
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

Paste a Gemini API key in the Streamlit sidebar **or** create `.streamlit/secrets.toml` from the included `.streamlit/secrets.toml.example` template. Never commit secrets.

The default model is `gemini-2.5-flash`; you can change the model ID in the UI if your key has access to a different supported model.

## Deploy for free on Streamlit Community Cloud

1. Create a GitHub repository and upload **the contents of this folder** (so `app.py` and `requirements.txt` are at repository root).
2. Visit https://share.streamlit.io/ and choose **Create app**. Select the repository, branch, and `app.py` as the entry point.
3. In **Advanced settings → Secrets**, add:

   ```toml
   GEMINI_API_KEY = "your-real-key"
   ```

4. Select Python **3.12** if needed, deploy, and open the generated Streamlit URL.
5. Never add `.streamlit/secrets.toml` or the real API key to GitHub.

## Test

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
python -m compileall -q app.py agent
```

A GitHub Actions workflow runs tests on each push and pull request. The unit tests mock network providers and Gemini. They do **not** guarantee that third-party services, quotas, or credentials work at deployment time.

## Research pipeline

1. **Plan**: Gemini proposes varied queries; deterministic search variants act as fallback.
2. **Search**: DDGS web metasearch, Wikipedia, and Crossref are queried independently. One provider's failure does not abort other searches.
3. **Organize**: URLs are deduplicated and given IDs `[S1]`, `[S2]`, etc.
4. **Synthesize**: Gemini receives only the gathered excerpts, explicit grounding rules, and citation IDs.
5. **Publish**: Streamlit shows the report, provider warnings, queries, and all source URLs; exports report Markdown and full research JSON.

## Important limitations

- Search excerpts/metadata are **not full-text verification**. Always open original papers before relying on consequential claims.
- Gemini can still hallucinate or incorrectly attribute claims. The app warns about missing or unknown source IDs but cannot verify semantic accuracy.
- Sources may be incomplete, inaccurate, unavailable, rate-limited, or blocked. Public endpoints and Gemini free quotas can change.
- Only English Wikipedia is queried; web and academic searches can include other languages.
- The agent does not browse arbitrary pages or run model-generated code. It intentionally does not store API keys or persistent research history.
- Do not put confidential topics into a publicly shared app without appropriate access controls.

## Project structure

```text
app.py                       # Streamlit UI
agent/core.py                # planner, provider integrations, synthesis
requirements.txt             # runtime dependencies
requirements-dev.txt         # test dependencies
tests/test_core.py           # unit tests
.github/workflows/tests.yml  # CI
.streamlit/config.toml       # UI configuration
.streamlit/secrets.toml.example
```

## Sources and docs

- Google SDK: https://github.com/googleapis/python-genai
- DDGS: https://pypi.org/project/ddgs/
- Crossref: https://www.crossref.org/documentation/retrieve-metadata/rest-api/
- Streamlit Cloud: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy
