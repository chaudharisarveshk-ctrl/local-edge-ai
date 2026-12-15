import re
import sqlite3
from pathlib import Path

DB_PATH = Path("knowledge.db")


def _build_fts_query(user_query: str) -> str:
    words = re.findall(r"[A-Za-z0-9]{3,}", user_query.lower())
    stop_words = {
        "what", "when", "where", "which", "who", "how", "why",
        "the", "and", "for", "with", "explain", "define",
    }
    keywords = [w for w in words if w not in stop_words]
    if not keywords:
        return ""
    return " OR ".join(f'"{w}"' for w in keywords)


def retrieve_context(query: str, max_results: int = 2, max_chars: int = 1200) -> str:
    if not DB_PATH.exists():
        return ""

    fts_query = _build_fts_query(query)
    if not fts_query:
        return ""

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        """
        SELECT title, content
        FROM articles
        WHERE articles MATCH ?
        ORDER BY bm25(articles)
        LIMIT ?;
        """,
        (fts_query, max_results),
    )
    rows = cur.fetchall()
    conn.close()

    passages = []
    for title, content in rows:
        trimmed = content[:max_chars].strip()
        passages.append(f"[{title}]\n{trimmed}")

    return "\n\n---\n\n".join(passages)