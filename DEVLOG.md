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

## Dec 16, 2026 - Multi-Pass Title-First Retrieval Upgrade in rag_engine.py
- **Problem:** Full natural-language queries (such as `"What is a monsoon and how does it affect climate?"` and `"what is summer season"`) failed to retrieve dedicated topic articles (`[Monsoon]`, `[Summer]`) because conversational filler words diluted keyword searches and incidental body/partial-title matches (such as `[Africa]` or `"Season"` entries) outranked exact titles.
- **Solution:**
  - Expanded `STOP_WORDS` in `rag_engine.py` to strip conversational filler words from natural-language questions.
  - Replaced single-query ranking with a 4-tier retrieval pipeline: Pass 0 exact full-title match (`LOWER(title) = ?`), Pass 1 partial title match (`title:"<keyword>"`), Pass 2 strict `AND` body match, and Pass 3 weighted `bm25(articles, 10.0, 1.0)` `OR` fallback.
- **Verification:** Tested in Streamlit (`app.py`) with multi-word natural queries (`What is a monsoon and how does it affect climate?`, `what is rainy season`) and confirmed grounded responses from the exact topic entries.