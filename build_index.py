import sqlite3
from pathlib import Path

CORPUS_PATH = Path("data/corpus.txt")
DB_PATH = Path("knowledge.db")


def parse_articles(file_path: Path):
    """Yield (title, content) pairs separated by blank lines."""
    current_lines = []

    with file_path.open("r", encoding="utf-8", errors="replace") as f:
        for raw_line in f:
            line = raw_line.rstrip("\r\n")

            if line.strip() == "":
                if current_lines:
                    title = current_lines[0].strip()
                    content = "\n".join(current_lines[1:]).strip()
                    if title and content:
                        yield title, content
                    current_lines = []
            else:
                current_lines.append(line)

        if current_lines:
            title = current_lines[0].strip()
            content = "\n".join(current_lines[1:]).strip()
            if title and content:
                yield title, content


def build_database() -> None:
    if not CORPUS_PATH.exists():
        raise FileNotFoundError(f"Could not find {CORPUS_PATH}.")

    if DB_PATH.exists():
        DB_PATH.unlink()

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("CREATE VIRTUAL TABLE articles USING fts5(title, content);")

    count = 0
    batch = []
    batch_size = 1000

    for title, content in parse_articles(CORPUS_PATH):
        batch.append((title, content))
        if len(batch) >= batch_size:
            cur.executemany(
                "INSERT INTO articles (title, content) VALUES (?, ?);",
                batch,
            )
            count += len(batch)
            batch.clear()

    if batch:
        cur.executemany(
            "INSERT INTO articles (title, content) VALUES (?, ?);",
            batch,
        )
        count += len(batch)

    conn.commit()
    conn.close()
    print(f"Successfully indexed {count} articles into {DB_PATH}")


if __name__ == "__main__":
    build_database()