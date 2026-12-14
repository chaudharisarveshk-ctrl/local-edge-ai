import json
import time
from datetime import datetime
import requests

# 1. Configuration: Where Ollama listens locally on your laptop
OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3.2:3b"
LOG_FILE = "audit_log.jsonl"

def ask_local_ai(prompt: str, system_role: str = "You are a concise, accurate offline assistant.") -> dict:
    # Record the exact start time so we can measure how fast your laptop replies
    start_time = time.time()
    
    # 2. Bundle the model name, instructions, and your question into a dictionary
    payload = {
        "model": MODEL_NAME,
        "system": system_role,
        "prompt": prompt,
        "stream": False  # Wait for the complete answer before returning it
    }
    
    # 3. Send the question to Ollama on localhost (stays 100% inside your laptop)
    response = requests.post(OLLAMA_URL, json=payload, timeout=120)
    response.raise_for_status()  # Stop and show a clear error if Ollama isn't running
    data = response.json()
    
    # Calculate total seconds taken
    elapsed = round(time.time() - start_time, 2)

    # 4. Build a structured log entry so YOU have full admin visibility
    record = {
        "timestamp": datetime.now().isoformat(),
        "model": MODEL_NAME,
        "prompt": prompt,
        "response": data.get("response", "").strip(),
        "latency_sec": elapsed
    }
    
    # 5. Append ("a") this entry as a new line in audit_log.jsonl
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")

    return record

# This block only runs when you execute `python core_engine.py` directly
if __name__ == "__main__":
    print("Asking local AI offline...")
    result = ask_local_ai("Explain in 3 bullet points why edge AI matters for electronics engineers.")
    print(f"\n[Answered in {result['latency_sec']} seconds]\n")
    print(result["response"])