# Q8 — Local LLM Structured-Output Service

## Setup

```bash
# 1. Make sure Ollama is running with llama3.2 (from Q7 setup)
ollama serve   # in one terminal

# 2. Run the FastAPI service
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8001

# 3. Expose via tunnel
cloudflared tunnel --url http://localhost:8001

# 4. Submit: https://<tunnel>.trycloudflare.com/extract
```

## Test locally

```bash
curl -X POST http://localhost:8001/extract \
  -H "Content-Type: application/json" \
  -d '{"text": "Invoice from Acme Corp. Amount due: $1500.00 USD. Due date: 2026-07-15"}'
```
