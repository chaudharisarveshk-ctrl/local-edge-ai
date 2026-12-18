import re
import sqlite3
from pathlib import Path

DB_PATH = Path("knowledge.db")

STOP_WORDS = {
    "what", "when", "where", "which", "who", "whom", "whose", "why", "how",
    "the", "and", "for", "with", "from", "into", "about", "between", "through",
    "does", "did", "done", "doing", "are", "was", "were", "been", "being",
    "have", "has", "had", "can", "could", "will", "would", "shall", "should",
    "may", "might", "must", "that", "this", "these", "those", "there", "their",
    "they", "them", "its", "it", "you", "your", "our", "we", "explain",
    "define", "definition", "describe", "tell", "give", "mean", "means",
    "affect", "affects", "effect", "effects", "work", "works", "used", "use",
    "using", "make", "makes", "made", "called", "known", "type", "types",
}


def _extract_keywords(user_query: str) -> list[str]:
    words = re.findall(r"[A-Za-z0-9]{3,}", user_query.lower())
    seen = set()
    keywords = []
    for w in words:
        if w not in STOP_WORDS and w not in seen:
            seen.add(w)
            keywords.append(w)
    return keywords


def _run_fts_query(cur: sqlite3.Cursor, fts_query: str, limit: int) -> list[tuple[str, str]]:
    cur.execute(
        """
        SELECT title, content
        FROM articles
        WHERE articles MATCH ?
        ORDER BY bm25(articles, 10.0, 1.0)
        LIMIT ?;
        """,
        (fts_query, limit),
    )
    return cur.fetchall()


def retrieve_context_with_sources(
    query: str, max_results: int = 3, max_chars: int = 1200
) -> tuple[str, list[str]]:
    if not DB_PATH.exists():
        return "", []

    keywords = _extract_keywords(query)
    if not keywords:
        return "", []

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    rows: list[tuple[str, str]] = []
    seen_titles: set[str] = set()

    def _add_rows(candidates: list[tuple[str, str]]) -> None:
        for title, content in candidates:
            if title not in seen_titles:
                seen_titles.add(title)
                rows.append((title, content))
                if len(rows) >= max_results:
                    break

    # Pass -1: Exact phrase match for multi-word titles (e.g., [my project])
    cleaned_q = re.sub(r"[^a-z0-9\s]", "", query.lower())
    cur.execute(
        "SELECT title, content FROM articles WHERE LOWER(title) = ? OR ? LIKE '%' || LOWER(title) || '%' LIMIT 5;",
        (cleaned_q, cleaned_q),
    )
    phrase_matches = [(t, c) for (t, c) in cur.fetchall() if len(t.split()) >= 2]
    _add_rows(phrase_matches)

    # Pass 0: Strict body match requiring ALL core keywords (finds [my project] when words are separated)
    if len(rows) < max_results and len(keywords) > 1:
        strict_query = " AND ".join(f'"{w}"' for w in keywords)
        _add_rows(_run_fts_query(cur, strict_query, max_results * 2))

    # Pass 1: Exact full-title match (e.g., [Summer], [Monsoon])
    for w in keywords:
        if len(rows) >= max_results:
            break
        cur.execute(
            "SELECT title, content FROM articles WHERE LOWER(title) = ? LIMIT 1;",
            (w,),
        )
        _add_rows(cur.fetchall())

    # Pass 2: Partial title match
    if len(rows) < max_results:
        title_query = " OR ".join(f'title:"{w}"' for w in keywords)
        _add_rows(_run_fts_query(cur, title_query, max_results * 2))

    # Pass 3: Broad fallback across all keywords
    if len(rows) < max_results:
        broad_query = " OR ".join(f'"{w}"' for w in keywords)
        _add_rows(_run_fts_query(cur, broad_query, max_results * 2))

    conn.close()

    passages = []
    titles = []
    for title, content in rows:
        titles.append(title)
        trimmed = content[:max_chars].strip()
        passages.append(f"[{title}]\n{trimmed}")

    return "\n\n---\n\n".join(passages), titles


def retrieve_context(query: str, max_results: int = 3, max_chars: int = 1200) -> str:
    context, _ = retrieve_context_with_sources(query, max_results=max_results, max_chars=max_chars)
    return context
    return context