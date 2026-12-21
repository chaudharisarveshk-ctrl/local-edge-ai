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

## Dec 18, 2026 - Source Citation Badges & Personal notes/ Loader (Day 4 + Day 5)

### What Was Built
- **Source Citation Badges (`rag_engine.py`, `core_engine.py`, `app.py`):**
  - Added `retrieve_context_with_sources()` to return both context text and matched source titles.
  - Added `"sources"` to the `record` dictionary in `core_engine.py`.
  - Appended `**Sources:** [Title]` badges to `reply` in `app.py` so citations render in the UI and persist in `st.session_state.messages`.
- **Personal Notes Indexing (`build_index.py`):**
  - Created `notes\my_project.txt` and added `parse_personal_notes()` to ingest `.txt` and `.md` files into `knowledge.db` (`50,442` total entries).
- **Retrieval Tuning (`rag_engine.py`):**
  - Added Pass -1 multi-word phrase matching.
  - Moved Strict Body `AND` match ahead of single-word exact title matches.
  - Increased `max_results` from `2` to `3`.

### Problems & Solutions
1. **`NameError` Risk in `core_engine.py`:** `core_engine.py` returns a `record` dict rather than a standalone `answer` variable. Solved by adding `"sources": sources` directly inside `record` and keeping `return record`.
2. **`IndentationError` on Line 64 (`return record`):** Unmatched indentation prevented `app.py` from loading. Solved by aligning `return record` to 4 spaces under `with open(...)`.
3. **`[Edge]` & `[Project]` Crowding Out `[my project]`:** Single-word exact title matches filled both slots before personal notes could rank. Solved by adding Pass -1 phrase matching, prioritizing Strict Body `AND` before single-word exact titles, and raising `max_results` to `3`.
4. **Verification:** Tested `"What does my local edge AI project use?"` in CLI; confirmed `[my project]` ranked **#1** (`Sources: ['my project', "Kitti's Hog-nosed Bat", 'Edge']`).

## Dec 20, 2026 — Multi-Note Indexing & v1 Freeze
- Verified clean baseline on commit `971a2ef` (`my project` ranked #1 in CLI smoke test).
- Added second personal note `notes/hardware_ideas.txt` (ESP32/UART sensor telemetry diagnostics).
- Re-indexed `knowledge.db` via `build_index.py`: 2 personal notes, 50,443 total entries.
- Confirmed cross-note CLI retrieval ranked `hardware ideas` #1 ahead of Wikipedia entries.
- Verified multi-turn Streamlit UI (`microcontroller`, `transformer`) preserves `Sources:` badges and latency across turns.
- Practiced live-modification drills (`max_chars` snippet cap and empty-file guard in `parse_personal_notes()`).
- Freezing `local-edge-ai` v1 baseline before starting the combined software + hardware project.

## Dec 21, 2026 — Double Block (Part 1 & Part 2)
- Part 1 (Defensive Indexing): Added `st_size == 0` guard in `build_index.py` (`parse_personal_notes()`), verified with temporary `empty_test.txt` (2 notes, 50,443 entries).
- Part 2 (Regression & Sync): Verified CLI retrieval (`my project`, `hardware ideas`) and Streamlit UI (`Sources:` badges, `22.66s` latency, strict refusal on `what is c programming`), then pushed a single `main` commit.