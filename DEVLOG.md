\## Day 1 — Dec 14, 2026

\- \*\*Built today:\*\* Installed Ollama (`llama3.2:3b`), set up `venv` inside `local-edge-ai`, installed `requests` and `streamlit`, and created `core\_engine.py` with `audit\_log.jsonl` logging.

\- \*\*Broke \& fixed:\*\* \[Write what tripped you up today, such as Python not being on PATH at first or model speed]

\- \*\*What I learned:\*\* \[Write one practical takeaway from today in your own words]

\- \*\*Next step:\*\* Build a simple local interface and add custom task/system roles on Day 2.

## Dec 15, 2026 - Simple English Wiki RAG & Local Knowledge Database Integration
- Downloaded and extracted `corpus.tgz` (`data/corpus.txt`) containing ~50,441 Simple English Wikipedia articles.
- Built `build_index.py` to stream articles into `knowledge.db` using a SQLite FTS5 virtual table (`50,441` rows indexed).
- Created `rag_engine.py` to query `knowledge.db` with BM25 ranking and wired `retrieve_context()` into `core_engine.py` with grounding rules and `temperature: 0.2`.
- Tested queries in the Streamlit UI (`app.py`) and verified logging in `audit_log.jsonl`.
- Kept `data/` and `*.db` excluded via `.gitignore` while committing code and devlog updates to GitHub.