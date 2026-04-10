import requests
import json
import time

# CONFIGURATION

API_URL = "http://192.168.1.100:8000/v1/chat/completions"
TIMEOUT = 60
MOCK_MODE = True  # Keep True (API is not accessible locally)


# LOAD JSON FILE

def load_data(file_path):
    try:
        with open(file_path, "r") as f:
            return json.load(f)
    except Exception as e:
        print(f"[ERROR] Failed to load JSON: {e}")
        return []

# CLEAN DATA FUNCTION

def clean_data(raw_data):
    """Standardizes messy JSON and filters invalid entries."""
    cleaned = []

    for entry in raw_data:
        try:
            entry_id = str(entry.get("id", ""))

            # Skip corrupted entries
            if not entry_id or "ERR_NOT_FOUND" in entry_id:
                continue

            title = entry.get("ArticleTitle") or entry.get("title") or "No Title"
            abstract = entry.get("abstract_text") or entry.get("Abstract")

            # Skip if abstract missing
            if not abstract:
                continue

            authors = entry.get("authorList") or entry.get("authors") or []
            if isinstance(authors, str):
                authors = [authors]

            cleaned.append({
                "id": entry_id,
                "title": title,
                "abstract": abstract,
                "authors": authors
            })

        except Exception as e:
            print(f"[ERROR] Skipping bad entry: {e}")
            continue

    return cleaned

# AI API CALL WITH RETRY

def get_ai_summary(entry, retries=3):
    """Calls LLaMA API with retry + timeout handling."""

    prompt = f"""
Summarize the clinical outcome of this study in one sentence:

Title: {entry['title']}
Abstract: {entry['abstract']}
"""

    # Mock mode (for local testing)
    if MOCK_MODE:
        time.sleep(1)
        return f"[MOCK AI] Clinical outcome summarized for ID {entry['id']}."

    payload = {
        "model": "llama-3.3-70b",
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.7
    }

    for attempt in range(retries):
        try:
            response = requests.post(API_URL, json=payload, timeout=TIMEOUT)
            response.raise_for_status()

            return response.json()['choices'][0]['message']['content']

        except requests.exceptions.Timeout:
            print(f"[Retry {attempt+1}] Timeout occurred...")

        except requests.exceptions.RequestException as e:
            print(f"[Retry {attempt+1}] Request failed: {e}")

        time.sleep(2)

    return "[FAILED] Could not get response after retries"

# MAIN FUNCTION

def main():
    print("\n Loading data...\n")

    raw_data = load_data("Data/data.json")

    if not raw_data:
        print("No data found. Check file path.")
        return

    print(f" Raw entries: {len(raw_data)}")

    cleaned_data = clean_data(raw_data)

    print(f"Cleaned valid entries: {len(cleaned_data)}\n")

    for entry in cleaned_data:
        print("--------------------------------------------------")
        print(f"ID: {entry['id']}")
        print(f"Title: {entry['title']}")

        print(" Generating AI Summary...")
        summary = get_ai_summary(entry)

        print(f"Summary: {summary}")

    print("\n Processing Complete\n")

# ENTRY POINT

if __name__ == "__main__":
    main()