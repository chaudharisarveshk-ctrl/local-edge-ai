# local-edge-ai

\## Overview

An offline Retrieval-Augmented Generation (RAG) assistant built with Python, Streamlit, Ollama, and SQLite FTS5. It pairs a \*\*50,441-article Simple English Wikipedia baseline\*\* with a dynamic \*\*`notes/` folder\*\* so personal project and E\&TC study notes rank alongside general knowledge—with source citation badges and per-query latency tracking.



\## Current Index (v1.0.0)

\- \*\*50,443 total entries\*\* in `knowledge.db` (50,441 Wikipedia articles + 2 personal notes: `my\_project.txt`, `hardware\_ideas.txt`)

\- \*\*Multi-pass retrieval\*\* (`rag\_engine.py`): exact/title-first and AND-first ranking

\- \*\*Streamlit UI\*\* (`app.py`): multi-turn chat history preserving `Sources:` badges and response latency



\## Adding Personal or College Notes

1\. Drop any UTF-8 `.txt` or `.md` file into `notes/`.

2\. Rebuild the index: `python build\_index.py`

3\. Run the UI: `venv\\Scripts\\activate` then `streamlit run app.py`

