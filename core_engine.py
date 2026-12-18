import json
import time
from datetime import datetime
import requests
from rag_engine import retrieve_context_with_sources

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3.2:3b"
LOG_FILE = "audit_log.jsonl"

DEFAULT_SYSTEM_ROLE = (
    "You are a careful, accurate offline assistant. "
    "Use the provided Reference Notes as your primary source of truth whenever available. "
    "If the Reference Notes do not contain the answer and you are not sure, say 'I am not sure' "
    "instead of guessing or inventing definitions."
)


def ask_local_ai(prompt: str, system_role: str = DEFAULT_SYSTEM_ROLE) -> dict:
    start_time = time.time()

    # 1. Search knowledge.db for relevant encyclopedia passages
    context, sources = retrieve_context_with_sources(prompt)

    # 2. Inject matching passages into the prompt sent to Ollama
    if context:
        final_prompt = (
            "Answer the question using the Reference Notes below. "
            "Do not invent facts beyond what is supported.\n\n"
            f"Reference Notes:\n{context}\n\n"
            f"User Question: {prompt}"
        )
    else:
        final_prompt = prompt

    payload = {
        "model": MODEL_NAME,
        "system": system_role,
        "prompt": final_prompt,
        "stream": False,
        "options": {
            "temperature": 0.2,
        },
    }

    response = requests.post(OLLAMA_URL, json=payload, timeout=120)
    response.raise_for_status()
    data = response.json()
    elapsed = round(time.time() - start_time, 2)

    record = {
        "timestamp": datetime.now().isoformat(),
        "model": MODEL_NAME,
        "prompt": prompt,
        "grounded": bool(context),
        "sources": sources,
        "response": data.get("response", "").strip(),
        "latency_sec": elapsed,
    }

    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")

    return record


if __name__ == "__main__":
    result = ask_local_ai("What is photosynthesis?")
    print("Grounded:", result["grounded"])
    print("Response:", result["response"])