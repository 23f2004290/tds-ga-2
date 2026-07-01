# Q8 — Local LLM Structured-Output Service

## Option A: Deploy to Render (recommended — no local setup)

The regex fallback works without any LLM, so this can run as a cloud service.

1. Push this folder as a Render Web Service (same as Q1/Q5/Q6).
2. Build: `pip install -r requirements.txt`
3. Start: `uvicorn main:app --host 0.0.0.0 --port $PORT`
4. Submit: `https://your-service.onrender.com/extract`

---

## Option B: Run locally with Ollama + Tunnel

> **IMPORTANT:** You need TWO tunnels — one for Q7 (Ollama direct) and one for Q8 (FastAPI wrapper).
> Do NOT reuse the Q7 tunnel URL for Q8.

```powershell
# Terminal 1 — Ollama (Q7 already running here)
$env:OLLAMA_ORIGINS="*"
ollama serve        # port 11434

# Terminal 2 — FastAPI wrapper for Q8
cd q8_llm_extract
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8002

# Terminal 3 — separate tunnel for Q8 (points to port 8002, NOT 11434)
cloudflared tunnel --url http://localhost:8002
```

Submit the **port 8002** tunnel URL + `/extract`, e.g.:
`https://xyz-new-tunnel.trycloudflare.com/extract`

## Verify it works first

```bash
curl http://localhost:8002/health
# should return {"status":"ok"}

curl -X POST http://localhost:8002/extract \
  -H "Content-Type: application/json" \
  -d '{"text": "Invoice from Acme-1234 Industries Ltd. Amount: $1500.00 USD. Due: 2026-07-15"}'
```
