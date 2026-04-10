# RightDoctors Technical Task

This project processes messy PubMed-style JSON data and generates one-line clinical summaries using a locally hosted LLaMA model.

# What it does

 Cleans inconsistent JSON fields (e.g., `ArticleTitle` vs `title`, `abstract_text` vs `Abstract`)
 Removes corrupted or incomplete entries
 Prepares a structured prompt using title + abstract
 Sends request to a local LLM API
 Handles timeouts and retries for reliability

# How to run

1. Install dependencies: pip install -r requirements.txt

2. Run the script: python main.py

# Notes

- The API runs on a private local network, so `MOCK_MODE` is enabled for testing.
- Retry logic and timeout handling are included to simulate real-world conditions.

# Tech used

- Python
- Requests (HTTP calls)
- LLaMA 3.3 70B (via local API)